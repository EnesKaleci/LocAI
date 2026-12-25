"""Local, text-only workflows. Jobs live only for the current server session."""
import asyncio
from time import time
from typing import Literal
from uuid import uuid4

from fastapi import HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from backend import desktop, security
from core import activity, manager, model, routing


class Job(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    goal: str = Field(min_length=1, max_length=2000)
    mode: Literal["auto", "code", "analysis"] = "auto"
    delay: int = Field(default=0, ge=0, le=1440)


def stages(job):
    role = {"code": "Kodlama", "analysis": "Veri analizi"}.get(job.mode)
    role = role or manager.classify(job.goal, [])
    key, prompt = manager.ROLES[role]
    return [
        ("Planlama", "general", "Bu görev için kısa bir çalışma planı hazırla."),
        (role + " uzmanı", key, prompt + " Planı uygula ve eksiksiz bir taslak üret."),
        ("Denetim", "reason", "Taslağı kontrol et. Yalnızca hataları ve düzeltme önerilerini yaz."),
        ("Sonuç", key, "Taslağı denetim önerilerine göre düzelt ve nihai yanıtı ver. " + prompt),
    ]


workers = {}


def stop_all():
    for task in workers.values():
        task.cancel()


def install(app, lock):
    jobs = {}

    async def execute(uid, job):
        row = jobs[uid]
        try:
            await asyncio.sleep(job.delay * 60)
            row["state"] = "Sırada"
            for label, key, instruction in stages(job):
                async with lock:
                    if "agents" in security.blocked:
                        row["state"] = "İzin kapalı"
                        return
                    row["state"] = label + " · " + routing.NAMES[key]
                    context = "\n".join(x["label"] + ": " + x["text"][:1800]
                                        for x in row["steps"][-2:])
                    question = job.goal + ("\nÖnceki çalışmalar:\n" + context if context else "")
                    async with activity.inference(key, "Ajan · " + label):
                        async for history, clipped in model.events([], question, False, [], key, instruction):
                            row["steps"].append(dict(label=label, text=history[-1]["content"], clipped=clipped))
                await asyncio.sleep(0)
            row["state"] = "Tamamlandı"
        except asyncio.CancelledError:
            row["state"] = "İptal edildi"
            raise
        except HTTPException as exc:
            row["state"] = "Hata · " + str(exc.detail)[:180]
        except Exception:
            row["state"] = "Yerel model işlemi tamamlanamadı."

    @app.post("/agents/queue")
    async def queue(request: Request, job: Job):
        desktop.origin(request)
        if "agents" in security.blocked:
            raise HTTPException(403, "Ajan izni kapalı.")
        if len(workers) >= 5:
            raise HTTPException(429, "En fazla beş etkin görev olabilir.")
        if len(jobs) >= 12:
            raise HTTPException(409, "Önce tamamlanan bir görevi silin.")
        uid = uuid4().hex
        jobs[uid] = dict(id=uid, goal=job.goal, state="Bekliyor", due=time()+job.delay*60, steps=[])
        task = asyncio.create_task(execute(uid, job))
        workers[uid] = task

        def finish(done):
            workers.pop(uid, None)
            if done.cancelled():
                jobs[uid]["state"] = "İptal edildi"

        task.add_done_callback(finish)
        return {"id": uid}

    @app.post("/agents/list")
    async def listing(request: Request):
        desktop.origin(request)
        return [dict(row, running=uid in workers) for uid, row in reversed(jobs.items())]

    @app.post("/agents/remove/{uid}")
    async def remove(request: Request, uid: str):
        desktop.origin(request)
        if uid in workers:
            workers[uid].cancel()
        else:
            jobs.pop(uid, None)
        return {"ok": True}
