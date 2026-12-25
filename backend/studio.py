"""Local image generation using a short-lived, offline SD process."""
import asyncio
import base64
import io
import secrets
import subprocess
import tempfile
from pathlib import Path
from typing import Literal

from fastapi import HTTPException, Request, Response
from PIL import Image, ImageOps
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from starlette.concurrency import run_in_threadpool

from backend.desktop import origin
from core import lifecycle

ENGINE = lifecycle.ROOT/"runtime/sd-0a45f1e/sd-cli.exe"
WEIGHTS = lifecycle.ROOT/"models/v1-5-pruned-emaonly-fp16.safetensors"
SIZES = {"square":(512,512),"portrait":(448,640),"landscape":(640,448)}


class Recipe(BaseModel):
    model_config = ConfigDict(extra="forbid",str_strip_whitespace=True)
    prompt: str = Field(min_length=1,max_length=1000,pattern=r"^[^<>\x00]+$")
    negative: str = Field(default="",max_length=500,pattern=r"^[^<>\x00]*$")
    size: Literal["square","portrait","landscape"]="square"
    steps: int = Field(default=20,ge=8,le=35)
    seed: int = Field(default=-1,ge=-1,le=2147483647)
    strength: float = Field(default=.55,ge=.1,le=.95)
    image: str = Field(default="",max_length=5000000)


def prepare(source, size, dest):
    try:
        raw=base64.b64decode(source,validate=True)
        with Image.open(io.BytesIO(raw),formats=["PNG","JPEG","WEBP"]) as img:
            if img.width*img.height>4000000 or min(img.size)<16:
                raise ValueError()
            ImageOps.fit(img.convert("RGB"),size,method=Image.Resampling.LANCZOS).save(dest,"PNG")
    except (OSError,Image.DecompressionBombError,ValueError,SyntaxError):
        raise HTTPException(422,"Kaynak görsel okunamadı.") from None


def png(path):
    with Image.open(path,formats=["PNG"]) as img:
        clean=img.convert("RGB")
        clean.info.clear()
        buf=io.BytesIO()
        clean.save(buf,"PNG")
        return buf.getvalue()


async def generate(request:Request):
    origin(request)
    raw=bytearray()
    async for part in request.stream():
        if len(raw)+len(part)>6*1024*1024:
            raise HTTPException(413,"Önizleme çok büyük.")
        raw.extend(part)
    try:
        data=Recipe.model_validate_json(raw)
    except ValidationError:
        raise HTTPException(422,"Tarif, boyut ve ayarları kontrol et. Açılı parantez kullanma.") from None
    if not ENGINE.is_file() or not WEIGHTS.is_file():
        raise HTTPException(503,"Görsel motoru eksik. LocAI kurulumunu tamamla.")
    size=SIZES[data.size]
    seed=data.seed if data.seed>=0 else secrets.randbelow(2**31)
    try:
        with tempfile.TemporaryDirectory(prefix="locai-art-") as folder:
            root=Path(folder)
            (root/"prompt.txt").write_text(data.prompt,encoding="utf8")
            args=[str(ENGINE),"--model",str(WEIGHTS),"--prompt-file","prompt.txt",
                  "--width",str(size[0]),"--height",str(size[1]),"--steps",str(data.steps),
                  "--cfg-scale","7","--seed",str(seed),"--output","result.png"]
            if data.negative:
                (root/"negative.txt").write_text(data.negative,encoding="utf8")
                args.extend(["--negative-prompt-file","negative.txt"])
            if data.image:
                await run_in_threadpool(prepare,data.image,size,root/"source.png")
                args.extend(["--init-img","source.png","--strength",str(data.strength)])
            async with lifecycle.guard:
                lifecycle.unload()
                proc=subprocess.Popen(args,cwd=root,stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW)
                try:
                    async with asyncio.timeout(300):
                        while proc.poll() is None:
                            if await request.is_disconnected():
                                raise HTTPException(499,"İstek iptal edildi.")
                            await asyncio.sleep(.3)
                finally:
                    if proc.poll() is None:
                        proc.kill()
                        proc.wait(timeout=10)
                if proc.returncode!=0 or not (root/"result.png").is_file():
                    raise HTTPException(502,"Görsel oluşturulamadı. Vulkan desteğini ve boş ekran kartı belleğini kontrol et.")
            image=await run_in_threadpool(png,root/"result.png")
            return Response(image,media_type="image/png",headers={"X-Seed":str(seed)})
    except TimeoutError:
        raise HTTPException(504,"Görsel işlemi 5 dakikada tamamlanmadı.") from None
    except (OSError,subprocess.SubprocessError):
        raise HTTPException(503,"Görsel motoru çalıştırılamadı. Kurulumu ve disk alanını kontrol et.") from None
