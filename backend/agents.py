"""Local, text-only workflows. Jobs live only for the current server session."""
import asyncio
import json
from core import store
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
    with store.connection() as db:
        db.execute("CREATE TABLE IF NOT EXISTS agent_jobs(id TEXT PRIMARY KEY, payload TEXT NOT NULL)")
        jobs = {r[0]: json.loads(r[1]) for r in db.execute("SELECT id,payload FROM agent_jobs ORDER BY rowid")}

    def save(row):
        with store.connection() as db:
            db.execute("INSERT INTO agent_jobs VALUES (?,?) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload",
                       (row["id"], json.dumps(row, ensure_ascii=False)))

    async def execute(uid, job):
        row = jobs[uid]
        try:
            await asyncio.sleep(max(0, row["due"] - time()))
            row["state"] = "Sırada"
            for index, (label, key, instruction) in enumerate(stages(job)):
                if index < len(row["steps"]):
                    continue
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
                save(row)
                await asyncio.sleep(0)
            row["state"] = "Tamamlandı"
        except asyncio.CancelledError:
            row["state"] = "İptal edildi"
            raise
        except HTTPException as exc:
            row["state"] = "Hata · " + str(exc.detail)[:180]
        except Exception:
            row["state"] = "Yerel model işlemi tamamlanamadı."

    def launch(uid, job):
        task = asyncio.create_task(execute(uid, job))
        workers[uid] = task

        def finish(done):
            workers.pop(uid, None)
            row = jobs[uid]
            if done.cancelled():
                row["state"] = "Bekliyor" if app.state.pausing and row["pending"] else "İptal edildi"
            row["pending"] = row["state"] == "Bekliyor"
            save(row)

        task.add_done_callback(finish)

    def resume():
        app.state.pausing = False
        for uid, row in jobs.items():
            if row["pending"]:
                if "agents" in security.blocked:
                    row.update(pending=False, state="İzin kapalı")
                    save(row)
                else:
                    launch(uid, Job(goal=row["goal"], mode=row["mode"]))

    async def pause():
        app.state.pausing = True
        tasks = list(workers.values())
        stop_all()
        await asyncio.gather(*tasks, return_exceptions=True)

    app.state.resume_jobs = resume
    app.state.pause_jobs = pause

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
        jobs[uid] = dict(id=uid, goal=job.goal, pending=True, mode=job.mode, state="Bekliyor", due=time()+job.delay*60, steps=[])
        save(jobs[uid])
        launch(uid, job)
        return {"id": uid}

    @app.post("/agents/list")
    async def listing(request: Request):
        desktop.origin(request)
        return [dict(row, running=uid in workers) for uid, row in reversed(jobs.items())]

    @app.post("/agents/remove/{uid}")
    async def remove(request: Request, uid: str):
        desktop.origin(request)
        if uid in workers:
            jobs[uid].update(pending=False, state="İptal edildi")
            save(jobs[uid])
            workers[uid].cancel()
        else:
            with store.connection() as db:
                db.execute("DELETE FROM agent_jobs WHERE id=?", (uid,))
            jobs.pop(uid, None)
        return {"ok": True}
