"""Local control center. Sampling is demand-driven and shared across tabs."""
import asyncio
import subprocess
import time

import psutil
from fastapi import HTTPException, Request
from starlette.concurrency import run_in_threadpool

from backend import desktop, security
from backend.automation import WIN
from core import activity, lifecycle, routing

sampling = asyncio.Lock()
sample = None
updated = 0


def resources():
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage(lifecycle.ROOT)
    result = dict(cpu=psutil.cpu_percent(interval=0.12), ram=ram.percent,
                  memory=[ram.total - ram.available, ram.total], free=disk.free,
                  gpu=None, vram=None, card="NVIDIA verisi yok")
    try:
        output = subprocess.check_output([
            WIN / "System32" / "nvidia-smi.exe",
            "--query-gpu=name,utilization.gpu,memory.used,memory.total",
            "--format=csv,noheader,nounits"], timeout=2, creationflags=subprocess.CREATE_NO_WINDOW,
            stderr=subprocess.DEVNULL, text=True)
        name, load, used, total = output.splitlines()[0].split(", ")
        result.update(card=name, vram=100 * float(used) / float(total),
                      video=[float(used)*1048576, float(total)*1048576])
        result["gpu"] = float(load)
    except (OSError, subprocess.SubprocessError, ValueError, IndexError, ZeroDivisionError):
        pass
    return result


def install(app, lock):
    @app.post("/center/state")
    async def state(request: Request):
        global sample, updated
        desktop.origin(request)
        async with sampling:
            if sample is None or time.monotonic() - updated >= 2:
                sample = await run_in_threadpool(resources)
                updated = time.monotonic()
        busy = lock.locked() or lifecycle.guard.locked() or bool(activity.running)
        status = lifecycle.state
        if status == "ok" and (not lifecycle.process or lifecycle.process.poll() is not None):
            status = "unavailable"
        return dict(resources=sample, status=status, busy=busy,
                    model=routing.NAMES.get(lifecycle.current),
                    idle=max(0, int(lifecycle.IDLE + lifecycle.last_used - time.monotonic())),
                    tasks=activity.snapshot(),
                    modules=[[v, k not in security.blocked] for k, v in security.LABELS.items()])

    @app.post("/center/sleep")
    async def sleep(request: Request):
        desktop.origin(request)
        if lock.locked() or lifecycle.guard.locked() or activity.running:
            raise HTTPException(409, "Önce devam eden işlemin bitmesini bekleyin.")
        async with lifecycle.guard:
            await run_in_threadpool(lifecycle.unload)
        return {"ok": True}
