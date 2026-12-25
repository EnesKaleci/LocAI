import asyncio
from array import array
from typing import Literal
import base64
import io
import os
from pathlib import Path
import subprocess
import wave

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field
from starlette.concurrency import run_in_threadpool

router = APIRouter(prefix="/voice")
ROOT = Path(__file__).resolve().parents[1]
PS = Path(os.environ["SystemRoot"])/"System32/WindowsPowerShell/v1.0/powershell.exe"
WHISPER = ROOT/"runtime/whisper/Release/whisper-cli.exe"
MODEL = ROOT/"models/ggml-base-q5_1.bin"
gate = asyncio.Lock()


def run(args, data):
    try:
        return subprocess.run(args, input=data, capture_output=True, check=True,
                              timeout=60, creationflags=subprocess.CREATE_NO_WINDOW).stdout
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "Ses işlemi zaman aşımına uğradı.") from None
    except (OSError, subprocess.CalledProcessError):
        raise HTTPException(503, "Yerel ses motoru çalıştırılamadı.") from None


_voice = None


def piper_wav(text):
    global _voice
    if _voice is None:
        from piper_tts import PiperVoice
        _voice = PiperVoice.load(str(ROOT/"models/tr_TR-dfki-medium.onnx"))
    buf = io.BytesIO()
    with wave.open(buf,"wb") as wav:
        _voice.synthesize_wav(text,wav)
    return buf.getvalue()


class Speech(BaseModel):
    engine: Literal["piper","tolga"] = "piper"
    model_config = ConfigDict(str_strip_whitespace=True)
    text: str = Field(min_length=1, max_length=3000)


@router.post("/speak")
async def speak(item: Speech):
    async with gate:
        if item.engine == "piper":
            try:
                audio = await run_in_threadpool(piper_wav, item.text)
                if len(audio)>44:
                    return Response(audio,media_type="audio/wav",headers={"X-Voice":"piper"})
            except Exception:
                # Keep speech available when the local voice file is missing or unusable.
                pass
        data = await run_in_threadpool(run, [PS,"-NoProfile","-NonInteractive","-ExecutionPolicy",
            "RemoteSigned","-File",ROOT/"tools/Speak.ps1"],base64.b64encode(item.text.encode())+b"\n")
    if not data.startswith(b"RIFF"):
        raise HTTPException(503,"Türkçe ses oluşturulamadı.")
    return Response(data,media_type="audio/wav",headers={"X-Voice":"tolga"})


@router.post("/listen")
async def listen(request: Request, model: Literal["base","small"]="base"):
    pcm = bytearray()
    async for block in request.stream():
        pcm.extend(block)
        if len(pcm)>960000:
            raise HTTPException(413,"En fazla 30 saniye konuşabilirsin.")
    if len(pcm)<12800 or len(pcm)%2 or max(map(abs,memoryview(pcm).cast('h')))<120:
        raise HTTPException(422,"Ses çok kısa veya sessiz. Tekrar dene.")
    # Amplify quiet input with bounded gain and headroom for peaks.
    samples = array("h", pcm)
    peak = max(map(abs, samples))
    if peak < 16000:
        gain = min(6, 24000 / peak)
        pcm = array("h", (round(x * gain) for x in samples)).tobytes()
    selected = MODEL if model == "base" else MODEL.with_name("ggml-small-q5_1.bin")
    buf = io.BytesIO()
    with wave.open(buf,"wb") as f:
        f.setparams((1,2,16000,0,"NONE",""))
        f.writeframes(pcm)
    async with gate:
        data = await run_in_threadpool(run,[WHISPER,"-m",selected,"-l","tr","-t","4",
                                         "-ng","-nt","-np","-otxt","-of","-","-f","-"],buf.getvalue())
    text = data.decode("utf-8",errors="replace").strip()
    if not text or text.startswith("[BLANK_AUDIO]"):
        raise HTTPException(422,"Konuşma algılanamadı.")
    return {"text":text}


