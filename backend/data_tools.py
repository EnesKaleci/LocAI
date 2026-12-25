"""Bounded in-memory table imports and local calendar tasks."""
import csv
import io
import math
import posixpath
import re
import zipfile
from datetime import datetime
from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from lxml import etree
from pydantic import BaseModel, ConfigDict, Field
from starlette.concurrency import run_in_threadpool
from backend.desktop import origin
from core import store

router = APIRouter(prefix="/data")
MB = 1024 * 1024


def initialize():
    with store.connection() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS agenda(
            id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
            due TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)""")
        columns = {r[1] for r in db.execute("PRAGMA table_info(agenda)")}
        for name in ("repeat_days", "priority", "advance"):
            if name not in columns:
                db.execute(f"ALTER TABLE agenda ADD COLUMN {name} INTEGER NOT NULL DEFAULT 0")


def xml(z, name):
    if z.getinfo(name).file_size > 12*MB:
        raise ValueError()
    root=etree.fromstring(z.read(name), etree.XMLParser(
        resolve_entities=False, load_dtd=False, no_network=True, huge_tree=False))
    if root.getroottree().docinfo.doctype:
        raise ValueError()
    return root


def strings(node):
    return "".join(t.text or "" for t in node.iter("{*}t"))


def excel(raw, index):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if len(z.infolist())>1500 or sum(i.file_size for i in z.infolist())>50*MB:
            raise ValueError()
        links={r.get("Id"):r.get("Target") for r in xml(z,"xl/_rels/workbook.xml.rels")
               if r.get("Type","").endswith("/worksheet") and not r.get("TargetMode")=="External"}
        sheets=[]
        for tab in xml(z,"xl/workbook.xml").findall("{*}sheets/{*}sheet"):
            rid=next((v for k,v in tab.attrib.items() if k.endswith("}id")),None)
            if rid in links and tab.get("state","visible")=="visible":
                sheets.append((tab.get("name"),links[rid]))
        if not 0<=index<len(sheets):
            raise ValueError()
        path=posixpath.normpath(posixpath.join("xl",sheets[index][1])).lstrip("/")
        if not path.startswith("xl/worksheets/"):
            raise ValueError()
        shared=[]
        if "xl/sharedStrings.xml" in z.namelist():
            shared=[strings(s) for s in xml(z,"xl/sharedStrings.xml").findall("{*}si")]
        def rows():
            for row in xml(z,path).iter("{*}row"):
                values=[]
                for cell in row.findall("{*}c"):
                    letters=re.match(r"^[A-Z]+",cell.get("r",""))
                    col=0
                    if letters:
                        for ch in letters[0]:
                            col=col*26+ord(ch)-64
                            if col>100:
                                raise ValueError()
                    else:
                        col=len(values)+1
                    values.extend([""]*(col-len(values)))
                    kind=cell.get("t","n")
                    v=cell.findtext("{*}v") or ""
                    if kind=="s":
                        v=shared[int(v)]
                    elif kind=="inlineStr":
                        v=strings(cell)
                    elif kind=="n" and v:
                        v=float(v)
                        if not math.isfinite(v):
                            raise ValueError()
                    values[col-1]=v
                yield values
        return table(rows(),[s[0] for s in sheets])


def table(rows,sheets):
    result=[]
    cells=chars=0
    for row in rows:
        if not any(x!="" for x in row):
            continue
        cells+=len(row)
        chars+=sum(len(str(x)) for x in row)
        if len(row)>100 or len(result)>=10001 or cells>150000 or chars>3*MB:
            raise HTTPException(413,"En fazla 10.000 veri satırı, 100 sütun ve 150.000 hücre. Daha küçük bir tablo seç.")
        result.append(row)
    if len(result)<2 and len(sheets)>1:
        return {"sheets":sheets,"rows":[],"headers":["Boş sayfa"]}
    if len(result)<2:
        raise HTTPException(422,"Başlık ve en az bir veri satırı gerekli.")
    width=max(map(len,result))
    return {"sheets":sheets,"rows":result[1:],"headers":[
        str(result[0][i])[:100] if i<len(result[0]) and result[0][i]!="" else f"Sütun {i+1}" for i in range(width)]}


def parse(raw,kind,index):
    try:
        if kind=="xlsx":
            return excel(raw,index)
        try:
            text=raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text=raw.decode("cp1254")
        try:
            dialect=csv.Sniffer().sniff(text[:8192],delimiters=";,\t")
        except csv.Error:
            dialect=csv.excel
        return table(csv.reader(io.StringIO(text,newline=""),dialect),["CSV"])
    except HTTPException:
        raise
    except (ValueError,KeyError,IndexError,TypeError,OSError,RuntimeError,zipfile.BadZipFile,csv.Error,etree.XMLSyntaxError):
        raise HTTPException(422,"Dosya okunamadı. Şifresiz bir XLSX veya CSV seç.") from None


@router.post("/table/{kind}")
async def upload(request:Request,kind:Literal["xlsx","csv"],sheet:int=0):
    origin(request)
    raw=bytearray()
    async for block in request.stream():
        if len(raw)+len(block)>8*MB:
            raise HTTPException(413,"En fazla 8 MB yükleyebilirsin.")
        raw.extend(block)
    return await run_in_threadpool(parse,bytes(raw),kind,sheet)


class Task(BaseModel):
    model_config=ConfigDict(extra="forbid",str_strip_whitespace=True)
    title:str=Field(min_length=1,max_length=180)
    due:datetime
    done:bool=False
    priority:int=Field(default=0,ge=0,le=2)
    advance:int=Field(default=0,ge=0,le=1440)
    repeat_days:int=Field(default=0,ge=0,le=365)


@router.get("/tasks")
def tasks():
    with store.connection() as db:
        return [dict(r) for r in db.execute("SELECT * FROM agenda ORDER BY done,due,id")]


@router.post("/tasks")
def create(request:Request,item:Task):
    origin(request)
    with store.connection() as db:
        key=db.execute("INSERT INTO agenda(title,due,done,priority,advance,repeat_days) VALUES(?,?,?,?,?,?)",
                       (item.title,item.due.isoformat(),item.done,item.priority,item.advance,item.repeat_days)).lastrowid
        return {"id":key}


@router.put("/tasks/{key}")
def update(request:Request,key:int,item:Task):
    origin(request)
    with store.connection() as db:
        previous=db.execute("SELECT done,due FROM agenda WHERE id=?", (key,)).fetchone()
        if previous and item.done and item.repeat_days and not previous["done"]:
            from datetime import timedelta
            if previous["due"] != item.due.isoformat():
                raise HTTPException(409,"Takvimi yenile.")
            now=datetime.now(item.due.tzinfo)
            count=max(1,(now-item.due).days//item.repeat_days+1)
            try:
                item.due += timedelta(days=count*item.repeat_days)
            except OverflowError:
                raise HTTPException(422,"Tarih aralık dışında.")
            item.done=False
        if not db.execute("UPDATE agenda SET title=?,due=?,done=?,priority=?,advance=?,repeat_days=? WHERE id=?",
                          (item.title,item.due.isoformat(),item.done,item.priority,item.advance,item.repeat_days,key)).rowcount:
            raise HTTPException(404,"Görev bulunamadı.")
    return {"id":key}


@router.delete("/tasks/{key}")
def remove(request:Request,key:int):
    origin(request)
    with store.connection() as db:
        db.execute("DELETE FROM agenda WHERE id=?",(key,))
    return {"id":key}
