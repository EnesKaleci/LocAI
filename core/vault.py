"""Windows user-bound DPAPI protection for committed SQLite images."""
import ctypes as c
from ctypes import wintypes as w
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path
import os
import sqlite3
import tempfile
import threading

MAGIC=b"LocAI-DPAPI-1\0"
SQLITE=b"SQLite format 3\0"
guard=threading.RLock()
error=None


class Blob(c.Structure):
    _fields_=[("cbData",w.DWORD),("pbData",c.c_void_p)]


crypt=c.WinDLL("crypt32",use_last_error=True)
kernel=c.WinDLL("kernel32",use_last_error=True)
kernel.LocalFree.argtypes=[c.c_void_p]
kernel.LocalFree.restype=c.c_void_p
for fn in (crypt.CryptProtectData,crypt.CryptUnprotectData):
    fn.argtypes=[c.POINTER(Blob),c.c_void_p,c.c_void_p,c.c_void_p,c.c_void_p,w.DWORD,c.POINTER(Blob)]
    fn.restype=w.BOOL


def dpapi(data,decrypt=False):
    if not data or len(data)>0x7fffffff:
        raise ValueError("Unsupported database size")
    buf=c.c_char_p(data)
    source=Blob(len(data),c.cast(buf,c.c_void_p))
    result=Blob()
    fn=crypt.CryptUnprotectData if decrypt else crypt.CryptProtectData
    # CRYPTPROTECT_UI_FORBIDDEN. Never use CRYPTPROTECT_LOCAL_MACHINE.
    if not fn(c.byref(source),None,None,None,None,1,c.byref(result)):
        raise c.WinError(c.get_last_error())
    try:
        return c.string_at(result.pbData,result.cbData)
    finally:
        c.memset(result.pbData,0,result.cbData)
        kernel.LocalFree(result.pbData)


def unpack(blob):
    if not blob.startswith(MAGIC):
        raise ValueError("Invalid LocAI archive")
    plain=dpapi(blob[len(MAGIC):],True)
    if not plain.startswith(SQLITE):
        raise ValueError("Invalid SQLite image")
    return plain


def atomic(path,blob):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,prefix=".locai-",delete=False) as f:
        temp=Path(f.name)
        try:
            f.write(blob)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        os.replace(temp,path)
    finally:
        temp.unlink(missing_ok=True)


def folder(path):
    return path.parent.parent/"backups"/"vault"


def stamp():
    return datetime.now().strftime("%Y%m%d-%H%M%S-%f")


def validate(raw):
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(raw)
        db.execute("PRAGMA temp_store=MEMORY")
        if db.execute("PRAGMA quick_check").fetchone()!=("ok",):
            raise ValueError("Invalid database")
        db.execute("SELECT sid,question,answer FROM turns LIMIT 0")


def snapshot(path,kind):
    with guard:
        blob=path.read_bytes()
        validate(unpack(blob))
        dest=folder(path)/(kind+"-"+stamp()+".locai")
        atomic(dest,blob)
        return dest.name


def daily(path):
    global error
    with guard:
        directory=folder(path)
        dest=directory/("daily-"+datetime.now().strftime("%Y%m%d")+".locai")
        try:
            if dest.exists():
                error=None
                return
            blob=path.read_bytes()
            validate(unpack(blob))
            atomic(dest,blob)
            for old in sorted(directory.glob("daily-????????.locai"))[:-7]:
                old.unlink()
            error=None
        except (OSError,ValueError,sqlite3.Error):
            error="Otomatik yedek alınamadı. Disk alanını ve klasör izinlerini kontrol et."


def migrate(path):
    if not path.exists():
        return
    with path.open("rb") as src:
        header=src.read(16)
    if header.startswith(MAGIC):
        return
    if header!=SQLITE or any(Path(str(path)+x).exists() for x in ("-wal","-shm","-journal")):
        raise ValueError("Unrecognized database or pending SQLite journal. Original preserved.")
    raw=path.read_bytes()
    validate(raw)
    blob=MAGIC+dpapi(raw)
    if unpack(blob)!=raw:
        raise ValueError("Protection failed. Original preserved.")
    archive=folder(path)/("migration-"+stamp()+".locai")
    atomic(archive,blob)
    if unpack(archive.read_bytes())!=raw:
        raise ValueError("Backup incomplete. Original preserved.")
    atomic(path,blob)


@contextmanager
def connection(path):
    with guard, closing(sqlite3.connect(":memory:")) as db:
        migrate(path)
        if path.exists():
            db.deserialize(unpack(path.read_bytes()))
        db.row_factory=sqlite3.Row
        db.execute("PRAGMA temp_store=MEMORY")
        db.execute("PRAGMA secure_delete=ON")
        before=db.execute("PRAGMA schema_version").fetchone()[0]
        with db:
            yield db
        if db.total_changes or not path.exists() or before!=db.execute("PRAGMA schema_version").fetchone()[0]:
            atomic(path,MAGIC+dpapi(db.serialize()))


def restore(path):
    """Offline only. Caller owns the same process lock as the desktop server."""
    files=sorted(folder(path).glob("*.locai"),key=lambda f:f.stat().st_mtime,reverse=True)
    if not files:
        print("Yedek yok.")
        return
    for i,f in enumerate(files,1):
        print(i,f.name)
    selected=input("Yedek numarası (iptal için Enter): ").strip()
    if not selected.isdecimal() or not 1<=int(selected)<=len(files):
        return
    picked=files[int(selected)-1]
    blob=picked.read_bytes()
    validate(unpack(blob))
    print("Seçilen yedek:",picked.name)
    if input("Mevcut hafıza değişecek. Devam için GERI YUKLE yaz: ")!="GERI YUKLE":
        return
    if path.exists():
        migrate(path)
        snapshot(path,"before-restore")
    atomic(path,blob)
    print("Hafıza geri yüklendi. LocAI'ı başlatabilirsin.")
