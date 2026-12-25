import asyncio
import ctypes
import msvcrt
import os
from pathlib import Path
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
LOG = ROOT/"logs"
LOG.mkdir(exist_ok=True)
STOP = LOG/"shutdown.request"
URL = "http://127.0.0.1:8000/"
silent = "--test" in sys.argv


def notice(text):
    if silent:
        print(text,flush=True)
    else:
        ctypes.windll.user32.MessageBoxW(None,text,"LocAI",64)


def acquire():
    try:
        handle.seek(0)
        msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
        return True
    except OSError:
        return False


async def run():
    import uvicorn
    from backend.main import app
    server = uvicorn.Server(uvicorn.Config(app,host="127.0.0.1",port=8000,
        access_log=False,proxy_headers=False,log_config=None,timeout_graceful_shutdown=10))
    async def watch():
        opened = False
        while True:
            if STOP.exists():
                server.should_exit = True
                return
            if server.started and not opened:
                opened = True
                if not silent:
                    os.startfile(URL)
            await asyncio.sleep(.25)
    task = asyncio.create_task(watch())
    try:
        await server.serve()
    finally:
        task.cancel()
        await asyncio.gather(task,return_exceptions=True)


def main():
    if "restore" in sys.argv:
        if not acquire():
            print("Önce LocAI'ı kapat.")
            return
        from core import store, vault
        vault.restore(store.DB)
        return
    if "stop" in sys.argv:
        if acquire():
            notice("LocAI zaten kapalı.")
            return
        STOP.touch()
        for _ in range(150):
            time.sleep(.2)
            if acquire():
                notice("LocAI kapatıldı.")
                return
        notice("Kapanış henüz tamamlanmadı.")
    elif acquire():
        STOP.unlink(missing_ok=True)
        asyncio.run(run())
    elif not silent:
        os.startfile(URL)


if __name__ == "__main__":
    with (LOG/"control.lock").open("a+b") as handle:
        try:
            main()
        except (Exception,SystemExit):
            (LOG/"control-error.txt").write_text(traceback.format_exc(), encoding="utf8")
            notice("Başlatıcı hatası. logs/control-error.txt dosyasını kontrol et.")
            raise
