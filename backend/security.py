"""Desktop-only controls and content-free event history."""
import asyncio
import ctypes
from datetime import datetime

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict
from starlette.concurrency import run_in_threadpool

from core import store, vault
from backend import mobile
from backend.desktop import origin, prompt_lock

router=APIRouter(prefix="/security")
LABELS={
    "research":"Belge araştırması ve raporlar",
    "agents":"Ajan otomasyonu",
    "computer":"Bilgisayar işlemleri",
    "files":"Çalışma klasörü",
    "vision":"Görsel analizi",
    "studio":"Görsel üretim motoru",
    "voice":"Ses tanıma ve okuma",
    "phone":"Telefon bağlantısı",
    "imports":"Belge ve tablo yükleme",
}
blocked=set()


def initialize():
    with store.connection() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS denied(name TEXT PRIMARY KEY);
            CREATE TABLE IF NOT EXISTS activity(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stamp TEXT NOT NULL, area TEXT NOT NULL, result TEXT NOT NULL);
        """)
        blocked.update(r[0] for r in db.execute("SELECT name FROM denied"))
    vault.daily(store.DB)


def record(area,result):
    with store.connection() as db:
        db.execute("INSERT INTO activity(stamp,area,result) VALUES(?,?,?)",
                   (datetime.now().isoformat(timespec="seconds"),area,result))
        db.execute("DELETE FROM activity WHERE id <= (SELECT max(id)-100 FROM activity)")


def module(path):
    path=path.rstrip("/")
    if path.startswith("/research/"):
        return "research"
    if path == "/agents/queue":
        return "agents"
    if path in ("/automation/cancel","/automation/power","/mobile/stop","/mobile/status"):
        return None
    if path=="/documents" or path.startswith("/data/table/"):
        return "imports"
    return {"automation":"computer","workspace":"files","developer":"files","voice":"voice",
            "vision":"vision","studio":"studio","mobile":"phone"}.get(path.split("/")[1])


async def protect(request,call_next):
    name=module(request.url.path) if request.method=="POST" else None
    if name in blocked:
        await run_in_threadpool(record,LABELS[name],"Engellendi")
        return JSONResponse({"detail":"Bu modül Güvenlik ayarlarında kapalı."},403)
    response=await call_next(request)
    if name and request.url.path!="/workspace/list":
        await run_in_threadpool(record,LABELS[name],"HTTP "+str(response.status_code))
    return response


@router.post("/status")
def status(request:Request):
    origin(request)
    with store.connection() as db:
        events=[dict(r) for r in db.execute("SELECT stamp,area,result FROM activity ORDER BY id DESC LIMIT 100")]
    files=sorted(vault.folder(store.DB).glob("*.locai"),key=lambda p:p.stat().st_mtime,reverse=True)
    return {"permissions":[{"name":k,"label":v,"enabled":k not in blocked} for k,v in LABELS.items()],
            "events":events,"count":len(files),"latest":files[0].name if files else None,"warning":vault.error}


class Permission(BaseModel):
    model_config=ConfigDict(extra="forbid",strict=True)
    name:str
    enabled:bool


def approve(text):
    if not prompt_lock.acquire(blocking=False):
        raise HTTPException(409,"Açık onay penceresini yanıtla.")
    try:
        return ctypes.windll.user32.MessageBoxW(None,text,"LocAI • Güvenlik",0x50124)==6
    finally:
        prompt_lock.release()


changes=asyncio.Lock()


@router.post("/permission")
async def permission(request:Request,item:Permission):
    origin(request)
    if item.name not in LABELS:
        raise HTTPException(422,"Bilinmeyen modül.")
    async with changes:
        text=LABELS[item.name]+(" açılsın mı?" if item.enabled else " kapatılsın mı?")
        if not await run_in_threadpool(approve,text):
            raise HTTPException(403,"İşlem iptal edildi.")
        with store.connection() as db:
            if item.enabled:
                db.execute("DELETE FROM denied WHERE name=?",(item.name,))
            else:
                db.execute("INSERT OR IGNORE INTO denied(name) VALUES(?)",(item.name,))
        if item.enabled:
            blocked.discard(item.name)
        else:
            blocked.add(item.name)
            if item.name == "agents":
                from backend import agents
                agents.stop_all()
            if item.name in ("phone","voice"):
                async with mobile.guard:
                    await mobile.shutdown()
        await run_in_threadpool(record,LABELS[item.name],"İzin açık" if item.enabled else "İzin kapalı")
        return {"ok":True}


@router.post("/backup")
def backup(request:Request):
    origin(request)
    if not approve("Yerel hafızanın şifreli yedeği oluşturulsun mu?"):
        raise HTTPException(403,"İşlem iptal edildi.")
    try:
        name=vault.snapshot(store.DB,"manual")
    except Exception:
        raise HTTPException(500,"Yedekleme başarısız. Disk alanını ve Windows hesabını kontrol et.") from None
    record("Yedek","Oluşturuldu")
    return {"name":name}


async def schedule():
    while True:
        await asyncio.sleep(900)
        await run_in_threadpool(vault.daily,store.DB)
