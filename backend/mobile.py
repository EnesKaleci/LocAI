"""Opt-in, single-peer LAN listener. No desktop routes or shared conversation store."""
import asyncio
from core import activity
from contextlib import nullcontext
import hashlib
import ipaddress
from pathlib import Path
import secrets
import socket
import ssl
import subprocess
import tempfile
import time

import psutil
import uvicorn
from fastapi import APIRouter, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from backend import voice
from backend.desktop import origin
from core import lifecycle, model, routing

ROOT=lifecycle.ROOT
PORT=8443
PRIVATE=[ipaddress.ip_network(s) for s in ("10.0.0.0/8","172.16.0.0/12","192.168.0.0/16")]
router=APIRouter(prefix="/mobile")
guard=asyncio.Lock()
active=None


def networks():
    found={}
    stats=psutil.net_if_stats()
    for name,addresses in psutil.net_if_addrs().items():
        if name not in stats or not stats[name].isup:
            continue
        for a in addresses:
            if a.family!=socket.AF_INET or not a.netmask:
                continue
            addr=ipaddress.ip_address(a.address)
            if any(addr in net for net in PRIVATE):
                found[a.address]=(name,ipaddress.ip_network((a.address,a.netmask),strict=False))
    return found


class Listener(uvicorn.Server):
    def capture_signals(self):
        return nullcontext()


class Link:
    def __init__(self,ip,network):
        self.ip=ip
        self.network=network
        self.host=f"{ip}:{PORT}"
        self.url="https://"+self.host
        self.expires=time.monotonic()+180
        self.pin=f"{secrets.randbelow(10**8):08d}"
        self.attempts=0
        self.key=None
        self.peer=None
        self.history=[]
        self.server=None
        self.task=None
        self.closed=False
        self.busy=asyncio.Lock()

    def valid(self):
        return not self.closed and time.monotonic()<self.expires and self.attempts<5

    def revoke(self):
        self.closed=True
        self.key=self.pin=None
        self.history.clear()
        if self.server:
            self.server.should_exit=True


def configure(link,app):
    with tempfile.TemporaryDirectory(prefix="LocAI-mobile-") as tmp:
        subprocess.run([str(voice.PS),"-NoProfile","-NonInteractive","-ExecutionPolicy","RemoteSigned",
            "-File",str(ROOT/"tools/MobileCertificate.ps1"),"-Address",link.ip,"-Folder",tmp],
            stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,check=True,timeout=25)
        cert=Path(tmp)/"mobile.crt"
        der=ssl.PEM_cert_to_DER_cert(cert.read_text(encoding="ascii"))
        link.fingerprint=hashlib.sha256(der).hexdigest().upper()
        cfg=uvicorn.Config(app,host=link.ip,port=PORT,ssl_certfile=str(cert),ssl_keyfile=str(Path(tmp)/"mobile.key"),
            access_log=False,log_config=None,proxy_headers=False,server_header=False,
            lifespan="off",ws="none",limit_concurrency=16,timeout_keep_alive=3,timeout_graceful_shutdown=4)
        cfg.load()
        cfg.ssl.minimum_version=ssl.TLSVersion.TLSv1_2
        return Listener(cfg)


def phone_app(link,chat_lock):
    app=FastAPI(openapi_url=None,docs_url=None,redoc_url=None)
    public=ROOT/"frontend/phone"
    from fastapi.staticfiles import StaticFiles
    app.mount("/math",StaticFiles(directory=ROOT/"frontend/public/math"),name="math")

    @app.middleware("http")
    async def restrict(request,call_next):
        host=request.headers.get("host")
        remote=ipaddress.ip_address(request.client.host)
        if (not link.valid() or host!=link.host or remote not in link.network
                or not any(remote in n for n in PRIVATE) or request.url.scheme!="https"):
            return JSONResponse({"detail":"Bağlantı kapalı."},403)
        if request.method=="POST":
            if request.headers.get("origin")!=link.url:
                return JSONResponse({"detail":"Kaynak reddedildi."},403)
            if request.url.path!="/pair":
                token=request.headers.get("authorization","")
                if not link.key or link.peer!=str(remote) or not secrets.compare_digest(
                        token.encode(),("Bearer "+link.key).encode()):
                    return JSONResponse({"detail":"Yeniden eşleştir."},401)
        elif request.method!="GET":
            return JSONResponse({},405)
        response=await call_next(request)
        response.headers.update({"Cache-Control":"no-store","Referrer-Policy":"no-referrer",
            "X-Content-Type-Options":"nosniff","Permissions-Policy":"camera=(), microphone=(self), display-capture=()",
            "Content-Security-Policy":"default-src 'self'; media-src 'self' blob:; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'self'"})
        return response

    async def body(request,limit):
        raw=bytearray()
        async with asyncio.timeout(15):
            async for block in request.stream():
                if len(raw)+len(block)>limit:
                    raise HTTPException(413,"İstek çok büyük.")
                raw.extend(block)
        if not link.valid():
            raise HTTPException(403,"Bağlantı sona erdi.")
        return raw.decode("utf8",errors="replace").strip()

    @app.get("/")
    async def page():
        return FileResponse(public/"index.html")

    @app.get("/phone.js")
    async def script():
        return FileResponse(public/"phone.js",media_type="text/javascript")

    @app.get("/phone.css")
    async def style():
        return FileResponse(public/"phone.css",media_type="text/css")

    @app.post("/pair")
    async def pair(request:Request):
        code=await body(request,32)
        if not link.pin or not secrets.compare_digest(link.pin.encode(),code.encode()):
            if link.pin:
                link.attempts+=1
            raise HTTPException(403,"Kod geçersiz veya kullanılmış.")
        link.pin=None
        link.peer=request.client.host
        link.key=secrets.token_urlsafe(32)
        link.expires=time.monotonic()+3600
        return {"key":link.key}

    @app.post("/chat")
    async def chat(request:Request):
        question=await body(request,12000)
        if not question or len(question)>3000:
            raise HTTPException(422,"1–3000 karakter yaz.")
        if chat_lock.locked() or link.busy.locked():
            raise HTTPException(429,"LocAI meşgul. Biraz sonra tekrar dene.")
        async with link.busy,chat_lock:
            key=routing.choose(question,link.history)
            async with activity.inference(key, "Telefon sohbeti"):
                async for history,truncated in model.events(link.history,question,False,key=key,mobile=True):
                    if not link.valid():
                        raise HTTPException(403,"Bağlantı kapandı.")
                    history[-1]["model_key"]=key
                    link.history=history[-16:]
                    return {"answer":history[-1]["content"],"model":routing.NAMES[key],"truncated":truncated}

    @app.post("/listen")
    async def listen(request:Request):
        from backend.security import blocked
        if "voice" in blocked:
            raise HTTPException(403,"Ses kapalı.")
        if link.busy.locked():
            raise HTTPException(429,"İşlem sürüyor.")
        async with link.busy:
            async with asyncio.timeout(90):
                return await voice.listen(request,model="small")

    @app.post("/speak")
    async def speak(request:Request):
        from backend.security import blocked
        if "voice" in blocked:
            raise HTTPException(403,"Ses kapalı.")
        text=await body(request,12000)
        if not text or len(text)>3000:
            raise HTTPException(422,"Sesli yanıt sınırı aşıldı.")
        if link.busy.locked():
            raise HTTPException(429,"İşlem sürüyor.")
        async with link.busy:
            return await voice.speak(voice.Speech(text=text))

    @app.post("/clear")
    async def clear():
        if link.busy.locked():
            raise HTTPException(429,"İşlem sürüyor.")
        link.history.clear()
        return {"ok":True}

    @app.post("/leave")
    async def leave():
        link.revoke()
        return {"ok":True}
    return app


async def serve(link,sock):
    task=asyncio.create_task(link.server.serve(sockets=[sock]))
    try:
        while link.valid() and not task.done():
            await asyncio.sleep(1)
            if networks().get(link.ip,(None,None))[1]!=link.network:
                break
    finally:
        link.revoke()
        await asyncio.gather(task,return_exceptions=True)
        sock.close()


async def shutdown():
    global active
    if active:
        active.revoke()
        if active.task:
            await asyncio.gather(active.task,return_exceptions=True)
        active=None


class Bind(BaseModel):
    ip:str=Field(max_length=15)


def install(app,chat_lock):
    @router.post("/status")
    async def status(request:Request):
        origin(request)
        result={"interfaces":[{"ip":ip,"name":pair[0]} for ip,pair in networks().items()]}
        if active and active.valid():
            result.update(url=active.url,code=active.pin,peer=active.peer,sha256=active.fingerprint,
                          seconds=max(0,int(active.expires-time.monotonic())))
        return result

    @router.post("/start")
    async def start(request:Request,config:Bind):
        global active
        origin(request)
        async with guard:
            from backend.security import blocked
            if "phone" in blocked:
                raise HTTPException(403,"Telefon erişimi kapalı.")
            nets=networks()
            if config.ip not in nets:
                raise HTTPException(400,"Yerel ağ adresi seç.")
            await shutdown()
            link=Link(config.ip,nets[config.ip][1])
            sock=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
            try:
                sock.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
                sock.bind((link.ip,PORT))
                link.server=await run_in_threadpool(configure,link,phone_app(link,chat_lock))
            except Exception:
                sock.close()
                raise HTTPException(503,"HTTPS başlatılamadı. Windows sertifika desteğini ve 8443 portunu kontrol et.") from None
            active=link
            link.task=asyncio.create_task(serve(link,sock))
            return await status(request)

    @router.post("/stop")
    async def stop(request:Request):
        origin(request)
        async with guard:
            await shutdown()
        return {"ok":True}

    app.include_router(router)
