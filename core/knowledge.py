import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from starlette.concurrency import run_in_threadpool
from core.store import connection

router = APIRouter(prefix="/documents")
ROOT = Path(__file__).resolve().parents[1]


def initialize():
    with connection() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS documents(
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, digest TEXT UNIQUE, count INTEGER);
        CREATE VIRTUAL TABLE IF NOT EXISTS passages USING fts5(
          doc UNINDEXED, location UNINDEXED, content UNINDEXED, terms);
        """)


def normalize(text):
    return text.lower().replace("ı","i").replace("i̇","i")


def ingest(name, raw):
    ext = Path(name).suffix.lower()
    if ext not in {".doc", ".docx", ".pdf", ".txt", ".md", ".csv"}:
        raise HTTPException(415, "Desteklenmeyen dosya türü.")
    digest = hashlib.sha256(raw).hexdigest()
    node = ROOT/"runtime/node/node.exe"
    command = ([str(node) if node.is_file() else "node", "--max-old-space-size=192", str(ROOT/"frontend/extract.cjs")]
               if ext == ".doc" else [sys.executable, str(ROOT/"core/extract.py"), ext])
    try:
        pages = json.loads(subprocess.run(command, input=raw, capture_output=True,
                                          timeout=35, check=True).stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        raise HTTPException(422, "Belge okunamadı. Biçimi, parolayı ve boyutu kontrol et.") from None
    parts = []
    for page, text in enumerate(pages, 1):
        text = re.sub(r"\s+", " ", text).strip()
        start = 0
        while start < len(text):
            end = min(start+900, len(text))
            if end < len(text):
                pos = text.rfind(" ", start+700, end)
                if pos > 0:
                    end = pos
            chunk = text[start:end]
            label = f"s. {page}" if ext == ".pdf" else f"bölüm {len(parts)+1}"
            parts.append((label, chunk, normalize(chunk)))
            if end == len(text):
                break
            start = end - 120
    if not parts:
        raise HTTPException(422, "Metin bulunamadı. Taranmış sayfalar için OCR gerekir.")
    if len(parts)>3500:
        raise HTTPException(413, "Belge çok uzun.")
    with connection() as db:
        cur = db.execute("INSERT OR IGNORE INTO documents(name,digest,count) VALUES(?,?,?)",
                         (name,digest,len(parts)))
        if not cur.rowcount:
            raise HTTPException(409, "Bu belge zaten eklenmiş.")
        key = cur.lastrowid
        db.executemany("INSERT INTO passages VALUES(?,?,?,?)", [(key,*part) for part in parts])
    return {"id":key}


@router.post("")
async def upload(request: Request, name: str):
    if not name.strip() or len(name)>180 or any(c in name for c in "\r\n/\\"):
        raise HTTPException(422, "Dosya adı geçersiz.")
    raw = bytearray()
    async for block in request.stream():
        raw.extend(block)
        if len(raw)>15*1024*1024:
            raise HTTPException(413, "Dosya en fazla 15 MB olabilir.")
    return await run_in_threadpool(ingest, name, bytes(raw))


@router.get("")
def documents():
    with connection() as db:
        return [dict(r) for r in db.execute("SELECT id,name,count FROM documents ORDER BY id DESC")]


@router.delete("/{key}")
def delete(key: int):
    with connection() as db:
        db.execute("DELETE FROM passages WHERE doc=?", (key,))
        db.execute("DELETE FROM documents WHERE id=?", (key,))
    return {"deleted":True}


def retrieve(question, ids):
    if not ids:
        return []
    keys = list(set(ids))
    sql = ",".join("?"*len(keys))
    stop = set("bir ve mi ne bu da de ile için göre olan nedir hangi kaç nasıl neden kim zaman belge belgede bana dosya lütfen".split())
    stop.update("nedir neydi dosyada belgedeki bana belgeyi özetle".split())
    words = [w for w in re.findall(r"\w+",normalize(question)) if w not in stop and len(w)>1]
    terms = " OR ".join(dict.fromkeys('"'+w[:5]+'"*' for w in words[:32]))
    query = f"""SELECT name,location,content FROM passages p JOIN documents d ON d.id=p.doc
                WHERE d.id IN ({sql})"""
    with connection() as db:
        if db.execute(f"SELECT count(*) FROM documents WHERE id IN ({sql})",keys).fetchone()[0]!=len(keys):
            raise HTTPException(404,"Seçilen belge silinmiş. Sayfayı yenile.")
        rows = db.execute(query+" AND passages MATCH ? ORDER BY rank LIMIT 4", (*keys,terms)).fetchall() if terms else []
        if not rows and re.search("özet|ana fikir|genel bakış|analiz et",question.lower()):
            # Sample across the selected documents instead of returning only the opening.
            pool = db.execute(query.replace("name,location,content","p.rowid")+" ORDER BY p.rowid",keys).fetchall()
            if len(pool)<=4:
                rows = db.execute(query+" ORDER BY p.rowid",keys).fetchall()
            else:
                rows = [db.execute(query+" AND p.rowid=?", (*keys,pool[round(i*(len(pool)-1)/3)][0])).fetchone() for i in range(4)]
    return [dict(r) for r in rows]



