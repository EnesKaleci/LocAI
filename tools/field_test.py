"""Interactive, offline cold boot and real microphone check for this machine."""
import json
import os
import socket
import subprocess
import sys
import time
import threading
from pathlib import Path
from datetime import datetime
import psutil
import httpx

ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
report=ROOT/"logs/M10-field.json"
report.parent.mkdir(exist_ok=True)
connected=threading.Event()
finished=threading.Event()


def online():
    adapters=psutil.net_if_stats()
    return any(info.isup and "loopback" not in name.lower() for name,info in adapters.items())


def monitor():
    while not finished.wait(.4):
        if online():
            connected.set()
            return


def run(*args):
    subprocess.run([sys.executable,"control.py",*args,"--test"],check=True,timeout=45)


def check():
    if online() or connected.is_set():
        raise RuntimeError("Ağ bağlantısı açık. Ethernet kablosunu çıkar, Wi-Fi varsa kapat.")


def test():
    check()
    threading.Thread(target=monitor,daemon=True).start()
    print("LocAI durduruluyor…")
    run("stop")
    for port in (8000,8080):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1",port))==0:
                raise RuntimeError(f"{port} hâlâ açık. Yeniden dene.")
    check()
    print("Çevrimdışı başlatılıyor…")
    proc=subprocess.Popen([sys.executable,"control.py","start","--test"],stdin=subprocess.DEVNULL,
                 stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    with httpx.Client(base_url="http://127.0.0.1:8000",trust_env=False,timeout=90) as client:
        for _ in range(100):
            if proc.poll() is not None:
                raise RuntimeError("Başlatıcı kapandı. logs/control-error.txt dosyasını kontrol et.")
            try:
                if client.get("/health").json().get("model")=="ok":
                    break
            except httpx.HTTPError:
                pass
            time.sleep(1)
        else:
            raise RuntimeError("Model yüklenemedi.")
        check()
        client.get("/").raise_for_status()
        result=client.post("/chat",json={"message":"Türkçe selam ver."}).raise_for_status().json()
        try:
            if not result["answer"].strip():
                raise RuntimeError("Model yanıtı boş.")
        finally:
            client.delete("/sessions/"+result["session_id"]).raise_for_status()
    check()
    state.update(cold_start=True,local_chat=True)
    print("Çevrimdışı açılış ve sohbet başarılı. Chrome penceresinde mikrofon testini tamamla.")
    browser=subprocess.run(["node","frontend/field-test.cjs"],capture_output=True,encoding="utf8",errors="replace",timeout=360)
    if browser.returncode:
        raise RuntimeError(browser.stderr[:450] or "Tarayıcı testi tamamlanamadı.")
    check()
    return {"cold_start":True,"local_chat":True,"real_microphone":True,"heard_reply":True}


if __name__=="__main__":
    state={"start":datetime.now().isoformat(timespec="seconds"),"passed":False}
    try:
        state.update(test())
        state["passed"]=True
        print("M10 OK - Test başarılı. Ethernet kablosunu takabilirsin.")
    except Exception as e:
        state["error"]=str(e)
        print("Test tamamlanamadı.",e)
    finally:
        finished.set()
        report.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding="utf8")
    sys.exit(0 if state["passed"] else 1)

