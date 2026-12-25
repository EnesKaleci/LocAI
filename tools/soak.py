import httpx, psutil, json, time, statistics, subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/"logs/M10-load.json"
times=[]
errors=[]
samples=[]
server=next(p for p in psutil.process_iter(["name"]) if p.info["name"]=="llama-server.exe")
start=time.monotonic()
with httpx.Client(base_url="http://127.0.0.1:8000",trust_env=False,timeout=100) as c:
    while time.monotonic()-start<600:
        sid=None
        try:
            for i in range(5):
                t=time.monotonic()
                q=["Türkçe olarak bir ormanı iki cümlede anlat.","Bu metni tek cümleye indir.",
                   "Bir ağacın yaşamını beş maddede açıkla.","Bunu bir paragrafta özetle.","Üç başlık öner."][i]
                payload={"message":q,"session_id":sid}
                if i%2:
                    with c.stream("POST","/chat/stream",json=payload) as r:
                        r.raise_for_status()
                        chunks=[json.loads(line) for line in r.iter_lines() if line]
                    sid=chunks[-1]["id"]
                    assert any(e.get("text") for e in chunks)
                else:
                    data=c.post("/chat",json=payload).raise_for_status().json()
                    sid=data["session_id"]
                    assert data["answer"].strip()
                times.append(round(time.monotonic()-t,3))
            assert len(c.get("/sessions/"+sid).raise_for_status().json())==10
        except Exception as e:
            errors.append(type(e).__name__)
            time.sleep(2)
        finally:
            if sid:
                c.delete("/sessions/"+sid).raise_for_status()
        if not samples or time.monotonic()-start-samples[-1][0]>=20:
            used=int(subprocess.check_output(["nvidia-smi","--query-gpu=memory.used","--format=csv,noheader,nounits"]))
            samples.append([round(time.monotonic()-start),round(psutil.virtual_memory().available/2**20),used,round(server.memory_info().private/2**20)])
        report=dict(seconds=round(time.monotonic()-start,1),completed=len(times),errors=errors,
                    median=statistics.median(times) if times else None,
                    p95=sorted(times)[int(.95*len(times))] if times else None,samples=samples)
        out.write_text(json.dumps(report))
        if len(errors)>=3: break
print(report)

