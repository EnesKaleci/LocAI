"""Explicit desktop file plans, constrained to the local workspace on Windows."""
import ctypes
import os
import re
import stat
from pathlib import Path
from typing import Literal

from docx import Document
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, model_validator
from backend.automation import ROOT, prompt_lock
from backend.desktop import origin

router = APIRouter(prefix="/workspace")
BASE = ROOT / "workspace"
FORMATS = {".txt", ".md", ".docx"}
LABELS = {"mkdir":"Klasör oluştur", "write":"Belge oluştur", "copy":"Kopyala",
          "move":"Taşı veya yeniden adlandır", "open":"Çalışma klasörünü aç"}


def checked(value):
    parts = value.replace("\\","/").split("/")
    if len(parts)>6 or len(value)>170 or any(
        not re.fullmatch(r"[\w() -][\w(). -]{0,69}",x)
        or x != x.strip(" .") or os.path.isreserved(x) or "~" in x
        for x in parts):
        raise ValueError("Geçersiz göreli yol")
    return "/".join(parts)


class Task(BaseModel):
    model_config = ConfigDict(extra="forbid",strict=True)
    action: Literal["mkdir","write","copy","move","open"]
    path: str = ""
    source: str = ""
    text: str = Field(default="",max_length=32000)

    @model_validator(mode="after")
    def validate_fields(self):
        if self.action=="open":
            if self.path or self.source or self.text:
                raise ValueError()
            return self
        self.path = checked(self.path)
        ext = Path(self.path).suffix.lower()
        if self.action=="mkdir":
            if ext:
                raise ValueError()
        elif ext not in FORMATS:
            raise ValueError()
        if self.action in ("copy","move"):
            self.source = checked(self.source)
            if Path(self.source).suffix.lower()!=ext:
                raise ValueError()
        elif self.source:
            raise ValueError()
        if self.action=="write":
            if not self.text.strip() or re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]",self.text):
                raise ValueError()
        elif self.text:
            raise ValueError()
        return self

    def label(self):
        return " · ".join(filter(None,[LABELS[self.action],self.source,self.path,
            f"{len(self.text)} karakter" if self.text else ""]))


class Batch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    steps: list[Task] = Field(min_length=1,max_length=5)


def safe(path):
    current = BASE
    for part in ["",*path.split("/")]:
        current = current / part
        try:
            info = current.lstat()
        except FileNotFoundError:
            continue
        if getattr(info,"st_file_attributes",0) & stat.FILE_ATTRIBUTE_REPARSE_POINT or (
                not stat.S_ISDIR(info.st_mode) and (not stat.S_ISREG(info.st_mode) or info.st_nlink!=1)):
            raise HTTPException(400,"Bağlantı veya özel dosya kullanılamaz.")
    if not current.resolve().is_relative_to(BASE.resolve()):
        raise HTTPException(400,"Çalışma klasörü dışına çıkılamaz.")
    return current


def confirm(steps):
    text = "\n".join(f"{i}. {s.label()}" for i,s in enumerate(steps,1))
    return ctypes.windll.user32.MessageBoxW(None,
        f"{BASE}\n\n{text}\n\nBu işlemleri onaylıyor musun?","LocAI • Dosyalar",0x50124)==6


def execute(step):
    safe("")
    BASE.mkdir(exist_ok=True)
    if step.action=="open":
        os.startfile(str(BASE))
        return
    target = safe(step.path)
    if target.exists():
        raise HTTPException(409,"Aynı isimde dosya veya klasör var.")
    if not target.parent.is_dir():
        raise HTTPException(400,"Önce üst klasörü oluştur.")
    if step.action=="mkdir":
        target.mkdir()
    elif step.action=="write":
        if target.suffix.lower()==".docx":
            doc=Document()
            for line in step.text.splitlines():
                doc.add_paragraph(line)
            with target.open("xb") as output:
                doc.save(output)
        else:
            with target.open("x",encoding="utf-8") as output:
                output.write(step.text)
    else:
        source=safe(step.source)
        if not source.is_file():
            raise HTTPException(404,"Kaynak bulunamadı.")
        if step.action=="move":
            # Windows rename fails if a destination already exists.
            source.rename(target)
        else:
            with source.open("rb") as stream:
                data=stream.read(10*1024*1024+1)
            if len(data)>10*1024*1024:
                raise HTTPException(413,"Kopyalama sınırı 10 MB.")
            with target.open("xb") as output:
                output.write(data)


@router.post("/list")
def entries(request:Request):
    origin(request)
    rows=[]
    try:
        safe("")
        for directory,folders,files in os.walk(BASE):
            allowed=[]
            for name in sorted(folders+files):
                relative=(Path(directory)/name).relative_to(BASE).as_posix()
                try:
                    path=safe(checked(relative))
                except (HTTPException,ValueError,OSError):
                    continue
                folder=name in folders
                if folder:
                    allowed.append(name)
                if folder or path.suffix.lower() in FORMATS:
                    rows.append({"path":relative,"folder":folder})
                if len(rows)>=500:
                    return {"items":rows,"limited":True}
            folders[:]=allowed
    except OSError:
        raise HTTPException(403,"Klasör okunamadı.") from None
    return {"items":rows,"limited":False}


@router.post("/run")
def run(batch:Batch,request:Request):
    origin(request)
    if not prompt_lock.acquire(blocking=False):
        raise HTTPException(409,"Açık onay penceresini yanıtla.")
    done=[]
    try:
        if not confirm(batch.steps):
            return {"done":[],"message":"İptal edildi."}
        for step in batch.steps:
            try:
                execute(step)
            except (OSError,HTTPException,ValueError) as exc:
                detail=exc.detail if isinstance(exc,HTTPException) else "Dosya işlemi başarısız."
                return {"done":done,"message":f"{len(done)+1}. adımda durdu. {detail}"}
            done.append(step.label())
        return {"done":done,"message":f"{len(done)} işlem tamamlandı."}
    finally:
        prompt_lock.release()
