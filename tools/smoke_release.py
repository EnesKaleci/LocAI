"""Run with the unpacked copy's own python.exe, from its root."""
from pathlib import Path
import json
import os
import hashlib
import sys
import subprocess
import time

root=Path.cwd()
assert Path(sys.executable).resolve().is_relative_to(root)
sys.path.insert(0,str(root))
import httpx
assert Path(httpx.__file__).resolve().is_relative_to(root)
manifest=json.loads((root/"SHA256.json").read_text())
assert not any(f.split("/")[0] in {"memory","logs","screenshots","backups"} for f in manifest)
assert not (root/"memory/locai.sqlite3").exists()
expected=(root/"VERSION").read_text().strip()
with httpx.Client(base_url="http://127.0.0.1:8000",trust_env=False,timeout=90) as c:
    proc=subprocess.Popen([sys.executable,"control.py","start","--test"])
    try:
        for _ in range(100):
            if proc.poll() is not None:
                raise RuntimeError("Startup failed")
            try:
                if c.get("/health").json()["model"]=="ok":
                    break
            except httpx.HTTPError:
                pass
            time.sleep(1)
        else:
            raise RuntimeError("Model timeout")
        assert c.get("/openapi.json").json()["info"]["version"]==expected
        assert c.get("/sessions").json()==[] and c.get("/memories").json()==[] and c.get("/documents").json()==[]
        assert "LocAI" in c.get("/").text
        print("READY",expected,flush=True)
        subprocess.run([root/"runtime/node/node.exe","-e","require('./frontend/node_modules/word-extractor')"],check=True)
        for path in ("/ui.js","/voice.js","/desktop.js","/ui.css"):
            assert c.get(path).is_success
        data=c.post("/chat",json={"message":"Türkçe bir selam ver."}).raise_for_status().json()
        assert data["answer"].strip()
        c.delete("/sessions/"+data["session_id"]).raise_for_status()
        assert c.get("/sessions").json()==[]
        print("CHAT OK",flush=True)
        result=c.post("/voice/speak",json={"text":"Merhaba LocAI. Bugün hava çok güzel."}).raise_for_status()
        import wave,io
        with wave.open(io.BytesIO(result.content)) as wav:
            pcm=wav.readframes(wav.getnframes())
            if wav.getframerate()!=16000:
                import numpy as np
                samples=np.frombuffer(pcm,dtype="<i2")
                pcm=np.interp(np.arange(0,len(samples),wav.getframerate()/16000),
                              np.arange(len(samples)),samples).astype("<i2").tobytes()
        heard=c.post("/voice/listen?model=small",content=pcm).raise_for_status().json()
        assert "merhaba" in heard["text"].lower()
        print("VOICE OK",flush=True)
    finally:
        if proc.poll() is None:
            subprocess.run([sys.executable,"control.py","stop","--test"],timeout=45,check=True)
        assert proc.wait(timeout=30)==0
