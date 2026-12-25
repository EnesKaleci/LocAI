"""Run with the app open. Delete only sessions created by this check."""
import json
import time
import httpx

with httpx.Client(base_url="http://127.0.0.1:8000",trust_env=False,timeout=180) as c:
    print(c.get("/models").raise_for_status().json(),flush=True)
    for engine in ("piper","tolga"):
        r=c.post("/voice/speak",json={"engine":engine,"text":"Merhaba, bugün nasılsın?"}).raise_for_status()
        assert r.headers["x-voice"]==engine and r.content.startswith(b"RIFF")
        print(engine,len(r.content),flush=True)
    for key,q,marker,stream in [
        ("code","Python ile bir sayının karesini alan kare isimli fonksiyonu yaz.","def kare",True),
        ("reason","3x + 6 = 27 denklemini çöz. Türkçe cevap ver.","7",False),
        ("reason","12 çarpı 8 kaç eder? Tek sayı yaz.","96",True),
        ("general","Sadece merhaba yaz.","merhaba",True)]:
        start=time.monotonic()
        sid=None
        try:
            r=c.post("/chat/stream" if stream else "/chat",json={"message":q}).raise_for_status()
            if stream:
                parts=[json.loads(s) for s in r.iter_lines()]
                sid=parts[-1].get("id")
                assert sid,parts[-1].get("error")
                answer="".join(p.get("text","") for p in parts)
                actual=parts[0]["model_key"]
            else:
                body=r.json()
                sid=body["session_id"]
                answer=body["answer"]
                actual=body["model_key"]
            print(key,actual,round(time.monotonic()-start,1),len(answer),marker in answer.lower(),flush=True)
            assert actual==key==c.get("/models").json()["current"]
            assert c.get("/sessions/"+sid).json()[-1]["model_key"]==key
            assert "<think>" not in answer and "</think>" not in answer
            assert marker in answer.lower()
        finally:
            if sid:
                c.delete("/sessions/"+sid).raise_for_status()

