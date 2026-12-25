import asyncio
from core import activity
from uuid import UUID, uuid4

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from core import settings as cfg
from core import manager, recall

from core import lifecycle, routing
app = FastAPI(lifespan=lifecycle.lifespan, title="LocAI Core", version="2.3.0", docs_url=None, redoc_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1"])
from core import store, knowledge
from backend import data_tools
store.initialize()
data_tools.initialize()
app.include_router(data_tools.router)
knowledge.initialize()
app.include_router(knowledge.router)
app.include_router(recall.router)
from backend.voice import router as voice_router
app.include_router(voice_router)
from backend.automation import router as automation_router
app.include_router(automation_router)
from backend.desktop import router as desktop_router
app.include_router(desktop_router)
from backend.workspace import router as workspace_router
app.include_router(workspace_router)
lock = asyncio.Lock()
from backend import mobile
mobile.install(app, lock)
from backend import center
center.install(app, lock)
from backend import agents
agents.install(app, lock)
from backend import research
research.install(app, lock)
from backend import developer
developer.install(app, lock)
from backend import security
security.initialize()
app.include_router(security.router)


@app.middleware("http")
async def local_only(request: Request, call_next):
    if request.headers.get("origin") not in (None, "http://127.0.0.1:8000"):
        return JSONResponse({"detail": "Kaynak kabul edilmedi."}, 403)
    return await security.protect(request,call_next)


class Chat(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    model: routing.Choice = "auto"
    documents: list[int] = Field(default_factory=list, max_length=10)
    message: str = Field(min_length=1, max_length=12000)
    project: str = Field(default="",max_length=60)
    recall: bool = False
    session_id: UUID | None = None


@app.get("/models")
async def models():
    return {"version":app.version, "current":lifecycle.current, "names":routing.NAMES}


@app.get("/health")
async def health():
    if lifecycle.state != "ok":
        return {"core":"ok","model":lifecycle.state,"idle_seconds":lifecycle.IDLE}

    async with httpx.AsyncClient(trust_env=False, timeout=3) as c:
        try:
            r = await c.get(cfg.MODEL_URL + "/health")
            if r.status_code == 200 and r.json()["status"] == "ok":
                return {"core": "ok", "model": "ok"}
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            pass
    return JSONResponse({"core": "ok", "model": "unavailable"}, 503)


@app.post("/chat")
async def chat(data: Chat):
    if lock.locked():
        raise HTTPException(429, "Model meşgul. Tekrar dene.")
    async with lock:
        sid = data.session_id or uuid4()
        old = store.history(data.session_id)
        steps = []
        async for item in manager.run(old,data,False):
            if isinstance(item,dict):
                steps.append(item)
                key = item["model_key"]
            else:
                history,truncated = item
        store.append(sid, history, key, data.project)
        return {"steps":steps, "model_key": key, "model_name": routing.NAMES[key], "session_id": sid, "answer": history[-1]["content"], "truncated": truncated,
                "removed_turns": (len(old) + 2 - len(history)) // 2}


@app.delete("/sessions/{sid}")
async def clear(sid: UUID):
    if lock.locked():
        raise HTTPException(429, "Yanıtın tamamlanmasını bekle.")
    store.remove(sid)
    return {"deleted": True}


import json
from pathlib import Path
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles



@app.middleware("http")
async def restrict_resources(request, call_next):
    response = await call_next(request)
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
        "connect-src 'self'; media-src 'self' blob:; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
    response.headers["Permissions-Policy"] = "camera=(self), microphone=(self), display-capture=(self)"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.post("/chat/plan")
async def preview(data: Chat):
    return manager.plan(data,store.history(data.session_id))


@app.post("/chat/stream")
async def stream_chat(data: Chat):
    async def chunks():
        if lock.locked():
            yield json.dumps({"error": "Model meşgul. Tekrar dene."}) + "\n"
            return
        async with lock:
            sid = data.session_id or uuid4()
            try:
                old = store.history(data.session_id)
                async for item in manager.run(old,data,True):
                    if isinstance(item,dict):
                        key = item["model_key"]
                        yield json.dumps(item) + "\n"
                    elif isinstance(item, str):
                        yield json.dumps({"text": item}) + "\n"
                    else:
                        history, truncated = item
                        store.append(sid, history, key, data.project)
                        yield json.dumps({"id": str(sid), "truncated": truncated,
                                          "removed": (len(old)+2-len(history))//2}) + "\n"
            except HTTPException as exc:
                yield json.dumps({"error": exc.detail}) + "\n"
    return StreamingResponse(chunks(), media_type="application/x-ndjson")


@app.get("/sessions/{sid}")
async def read_session(sid: UUID):
    return store.history(sid, full=True)


@app.get("/sessions")
async def titles():
    return store.titles()


class Note(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    text: str = Field(min_length=1, max_length=250, pattern=r"^[^<>\x00]+$")


@app.get("/memories")
async def memories():
    return store.notes()


@app.post("/memories")
async def remember(note: Note):
    return store.change(note.text)


@app.put("/memories/{key}")
async def edit(key: int, note: Note):
    return store.change(note.text, key)


@app.delete("/memories/{key}")
async def forget(key: int):
    return store.change(key=key)


from typing import Literal
from backend import vision, studio


@app.post("/vision/{mode}")
async def inspect_image(request: Request, mode: Literal["photo","screen","ocr"]):
    if lock.locked():
        raise HTTPException(429, "Model meşgul. Yanıtı bekle.")
    async with lock:
        with activity.track("Görsel analizi"):
            return await vision.analyze(request,mode)


@app.post("/studio/render")
async def render_image(request: Request):
    if lock.locked():
        raise HTTPException(429, "Önce devam eden işlemin tamamlanmasını bekle.")
    async with lock:
        with activity.track("Görsel üretimi"):
            return await studio.generate(request)


app.mount("/", StaticFiles(directory=Path(__file__).resolve().parents[1]/"frontend"/"public",
                           html=True), name="ui")







