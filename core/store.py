"""Local-only storage. Each completed turn is an atomic insert."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from fastapi import HTTPException

DB = Path(__file__).resolve().parents[1] / "memory" / "locai.sqlite3"


@contextmanager
def connection():
    db = sqlite3.connect(DB, timeout=5)
    try:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA secure_delete=ON")
        with db:
            yield db
    finally:
        db.close()


def initialize():
    DB.parent.mkdir(exist_ok=True)
    with connection() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS turns(
            id INTEGER PRIMARY KEY, sid TEXT NOT NULL, question TEXT NOT NULL,
            answer TEXT NOT NULL, kept INTEGER NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS projects(name TEXT PRIMARY KEY,note TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS by_chat ON turns(sid,id);
        CREATE TABLE IF NOT EXISTS notes(
            id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT NOT NULL);
        """)
        if "project" not in {row[1] for row in db.execute("PRAGMA table_info(turns)")}:
            db.execute("ALTER TABLE turns ADD COLUMN project TEXT NOT NULL DEFAULT ''")
        if "model_key" not in {row[1] for row in db.execute("PRAGMA table_info(turns)")}:
            db.execute("ALTER TABLE turns ADD COLUMN model_key TEXT NOT NULL DEFAULT 'general'")


def titles():
    with connection() as db:
        return [dict(row) for row in db.execute("""
            SELECT t.sid AS id, substr(t.question,1,100) AS title, t.project FROM turns t
            JOIN (SELECT min(id) first_id, max(id) last_id FROM turns GROUP BY sid) s
            ON t.id=s.first_id ORDER BY last_id DESC""")]


def history(sid, full=False):
    if not sid:
        return []
    with connection() as db:
        key = (str(sid),)
        last = db.execute("SELECT kept FROM turns WHERE sid=? ORDER BY id DESC LIMIT 1", key).fetchone()
        if not last:
            raise HTTPException(404, "Sohbet bulunamadı.")
        rows = db.execute("SELECT question,answer,model_key FROM turns WHERE sid=? ORDER BY id DESC LIMIT ?",
                          (*key, -1 if full else last[0])).fetchall()
        return [msg for q,a,k in reversed(rows) for msg in (
            {"role":"user","content":q}, {"role":"assistant","content":a,"model_key":k})]


def append(sid, messages, key='general', project=''):
    with connection() as db:
        db.execute("INSERT INTO turns(sid,question,answer,kept,model_key,project) VALUES(?,?,?,?,?,?)",
                   (str(sid), messages[-2]["content"], messages[-1]["content"], len(messages)//2,key,project))


def remove(sid):
    with connection() as db:
        if not db.execute("DELETE FROM turns WHERE sid=?", (str(sid),)).rowcount:
            raise HTTPException(404, "Sohbet bulunamadı.")


def notes():
    with connection() as db:
        return [dict(row) for row in db.execute("SELECT id,text FROM notes ORDER BY id")]


def change(text=None, key=None):
    with connection() as db:
        if key is None:
            key = db.execute("INSERT INTO notes(text) VALUES(?)",(text,)).lastrowid
        elif text is None:
            if not db.execute("DELETE FROM notes WHERE id=?", (key,)).rowcount:
                raise HTTPException(404, "Kayıt bulunamadı.")
        elif not db.execute("UPDATE notes SET text=? WHERE id=?", (text,key)).rowcount:
            raise HTTPException(404, "Kayıt bulunamadı.")
        size = db.execute("SELECT coalesce(sum(length(text)+5),0) FROM notes").fetchone()[0]
        if size > 1000:
            raise HTTPException(422, "Hafıza alanı dolu. Önce bir kaydı kısalt veya sil.")
    return {"id": key}
