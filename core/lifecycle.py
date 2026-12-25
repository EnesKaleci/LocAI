import asyncio
from contextlib import asynccontextmanager
from pathlib import Path
import socket
import subprocess
import time

import httpx
from fastapi import HTTPException
from core.routing import FILES
from core.settings import MODEL_URL

ROOT = Path(__file__).resolve().parents[1]
IDLE = 15 * 60
process = None
last_used = 0
state = "sleeping"
current = None
guard = asyncio.Lock()


def unload():
    global process, state, current
    if process and process.poll() is None:
        process.terminate()
        process.wait(timeout=10)
    current = None
    process = None
    state = "sleeping"


async def wake(key='general'):
    global process, state, current, last_used
    if process and process.poll() is None and state == "ok" and current == key:
        return
    path = ROOT/"models"/FILES[key]
    projector = ROOT/"models/mmproj-Qwen3VL-2B-Instruct-Q8_0.gguf"
    if not path.is_file() or (key == "vision" and not projector.is_file()):
        raise HTTPException(503, "Seçilen yerel model dosyası bulunamadı.")
    unload()
    state = "starting"
    try:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 8080))
        process = subprocess.Popen([
            ROOT/"runtime/b13700/llama-server.exe", "-m", path,
            *(["--mmproj",projector] if key=="vision" else []),
            "--alias","LocAI","--offline","--host","127.0.0.1","--port","8080",
            "--cache-ram","256","-c","8192" if key=="vision" else "4096","-np","1","-ngl","99","-fa","on","-ctk","q8_0","-ctv","q8_0",
            *(["--reasoning","on","--reasoning-format","deepseek","--reasoning-budget","768"]
              if key == "reason" else ["--reasoning","off"]),
            "--no-agent","--no-ui-mcp-proxy","--cors-origins",MODEL_URL
        ], cwd=ROOT, creationflags=subprocess.CREATE_NO_WINDOW, stdin=subprocess.DEVNULL,
           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        async with httpx.AsyncClient(trust_env=False, timeout=1) as client:
            for _ in range(120):
                if process.poll() is not None:
                    break
                try:
                    if (await client.get(MODEL_URL+"/health")).status_code == 200:
                        current = key
                        state = "ok"
                        last_used = time.monotonic()
                        return
                except httpx.HTTPError:
                    pass
                await asyncio.sleep(.5)
    except OSError:
        pass
    finally:
        if state != "ok":
            unload()
            state = "unavailable"
    raise HTTPException(503,"Model başlatılamadı. 8080 bağlantı noktasını kontrol et.")


@asynccontextmanager
async def active(key='general'):
    global last_used
    async with guard:
        await wake(key)
        try:
            yield
        finally:
            last_used = time.monotonic()


def check_idle():
    if not guard.locked() and state == "ok" and time.monotonic()-last_used >= IDLE:
        unload()


async def monitor():
    try:
        async with guard:
            await wake()
    except HTTPException:
        pass
    while True:
        check_idle()
        await asyncio.sleep(1)


@asynccontextmanager
async def lifespan(app):
    from backend import security
    backup = asyncio.create_task(security.schedule())
    task = asyncio.create_task(monitor())
    app.state.resume_jobs()
    try:
        yield
    finally:
        from backend import mobile
        await app.state.pause_jobs()
        await mobile.shutdown()
        task.cancel()
        backup.cancel()
        await asyncio.gather(task,backup,return_exceptions=True)
        unload()

