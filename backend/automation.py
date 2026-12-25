"""Fixed local shortcuts. Only Windows can confirm a launch."""
import ctypes
import os
from pathlib import Path
import subprocess
import threading
from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict

router = APIRouter(prefix="/automation")
prompt_lock = threading.Lock()
ROOT = Path(__file__).resolve().parents[1]
WIN = Path(os.environ["SystemRoot"])
ACTIONS = {
    "calculator": ("Hesap Makinesi", [WIN/"System32/calc.exe"]),
    "notepad": ("Not Defteri", [WIN/"System32/notepad.exe"]),
    "folder": ("LocAI proje klasörü", [WIN/"explorer.exe", ROOT]),
}


class Action(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["calculator", "notepad", "folder"]


def confirm(title):
    # Yes/No, default No, foreground, topmost.
    return ctypes.windll.user32.MessageBoxW(
        None, f"{title} açılsın mı?", "LocAI • İşlem onayı", 0x50124
    ) == 6


@router.post("/open")
def launch(data: Action, request: Request):
    if request.headers.get("origin") != "http://127.0.0.1:8000":
        raise HTTPException(403, "Yerel arayüz gerekli.")
    if not prompt_lock.acquire(blocking=False):
        raise HTTPException(409, "Önce açık onay penceresini yanıtla.")
    try:
        title, args = ACTIONS[data.action]
        if not confirm(title):
            return {"message": "İşlem iptal edildi."}
        try:
            subprocess.Popen(args, cwd=WIN, shell=False)
        except OSError:
            raise HTTPException(503, "Uygulama başlatılamadı.") from None
        return {"message": f"{title} için açma isteği Windows’a iletildi."}
    finally:
        prompt_lock.release()

