"""Local Windows backup for this PC. Include only explicit application inputs."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT=Path(__file__).resolve().parents[1]
VERSION=(ROOT/"VERSION").read_text().strip()
NAME="LocAI-"+VERSION
OUT=ROOT/"releases"
OUT.mkdir(exist_ok=True)
ARCHIVE=OUT/(NAME+".zip")
STAGE=OUT/NAME
PYTHON="runtime/python/cpython-3.13.18-windows-x86_64-none"
files={}


def add(src,dest=None):
    path=ROOT/src
    key=dest or src
    if not path.is_file() or path.is_symlink():
        raise ValueError(path)
    files[key]=path


def tree(src,dest=None):
    for p in (ROOT/src).rglob("*"):
        if not p.is_file() or p.is_symlink() or "__pycache__" in p.parts or p.suffix in {".pyc",".pyo",".sqlite",".sqlite3",".db",".log"}:
            continue
        add(str(p),((Path(dest or src))/p.relative_to(ROOT/src)).as_posix())


import os
BASE=Path(os.environ.get("LOCAI_RUNTIME_ROOT",ROOT))
def base(src,dest):
    for p in (BASE/src).rglob("*"):
        if not p.is_file() or p.is_symlink() or "__pycache__" in p.parts or p.suffix.lower() in {".pyc",".log",".db",".sqlite3",".pyo",".env",".key"}:
            continue
        if p.name.startswith(".env") or p.name in {"direct_url.json",".npmrc",".pypirc"} or (p.suffix==".pem" and p.name!="cacert.pem"): continue
        add(str(p),(Path(dest)/p.relative_to(BASE/src)).as_posix())

for f in ("LocAI-Geri-Yukle.cmd","LICENSE","THIRD_PARTY.md","CONTRIBUTING.md","SECURITY.md","control.py","VERSION","requirements.lock","README.md","README.en.md","frontend/package-lock.json","frontend/package.json","LocAI-Core.cmd","M10-Test.cmd","M3-Test.cmd"):
    add(f)
for f in (ROOT/"frontend").glob("*.cjs"):
    add(str(f),"frontend/"+f.name)
for directory in ("backend","core","frontend/public","frontend/phone","docs","tests","tools"):
    tree(directory)
for directory in ("runtime/b13700","runtime/sd-0a45f1e","runtime/whisper/Release","frontend/node_modules"):
    base(directory,directory)
base(PYTHON,"runtime/py")
base(".venv/Lib/site-packages","runtime/py/Lib/site-packages")
add(shutil.which("node"),"runtime/node/node.exe")
for model in ("Qwen3-8B-Q4_K_M.gguf","ggml-base-q5_1.bin","ggml-small-q5_1.bin"):
    add(str(BASE/"models"/model),"models/"+model)
expected={
    "models/Qwen3-8B-Q4_K_M.gguf":"d98cdcbd03e17ce47681435b5150e34c1417f50b5c0019dd560e4882c5745785",
    "models/ggml-base-q5_1.bin":"422f1ae452ade6f30a004d7e5c6a43195e4433bc370bf23fac9cc591f01a8898",
    "models/ggml-small-q5_1.bin":"ae85e4a935d7a567bd102fe55afc16bb595bdb618e11b2fc7591bc08120411bb"}
add("docs/1.1.0.md")
add("docs/models-1.1.json")
for item in json.loads((ROOT/"docs/models-1.1.json").read_text()) + json.loads((ROOT/"docs/vision.json").read_text()):
    key="models/"+item["name"]
    add(str(BASE/key),key)
    expected[key]=item["hash"]
for item in json.loads((ROOT/"docs/image-model.json").read_text()):
    if item["name"].endswith(".safetensors"):
        key="models/"+item["name"]
        add(str(BASE/key),key)
        expected[key]=item["hash"]
if ARCHIVE.exists() or STAGE.exists():
    raise FileExistsError(NAME)
manifest={}
with zipfile.ZipFile(ARCHIVE,"x",allowZip64=True) as z:
    for key,source in sorted(files.items()):
        with source.open("rb") as f:
            checksum=hashlib.file_digest(f,"sha256").hexdigest()
        if key in expected and checksum!=expected[key]:
            raise ValueError(key)
        manifest[key]=checksum
        z.write(source,NAME+"/"+key)
    for filename,mode in [("LocAI.cmd","start"),("LocAI-Kapat.cmd","stop")]:
        data=('@echo off\r\ncd /d "%~dp0"\r\n"runtime\\py\\python.exe" control.py '+mode+'\r\nif errorlevel 1 pause\r\n').encode()
        z.writestr(NAME+"/"+filename,data)
        manifest[filename]=hashlib.sha256(data).hexdigest()
    z.writestr(NAME+"/SHA256.json",json.dumps(manifest,indent=2))
print("Created",ARCHIVE.stat().st_size,flush=True)
with zipfile.ZipFile(ARCHIVE) as z:
    for name,digest in manifest.items():
        with z.open(NAME+"/"+name) as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=digest:
                raise ValueError(name)
with ARCHIVE.open("rb") as f:
    checksum=hashlib.file_digest(f,"sha256").hexdigest()
ARCHIVE.with_suffix(".sha256").write_text(checksum+"  "+ARCHIVE.name+"\n")
print(len(manifest),"files verified",checksum)
