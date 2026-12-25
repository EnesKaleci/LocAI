import httpx, subprocess, time, re, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sentences=["Yarın öğleden sonra saat üçte kütüphaneye gideceğim.",
           "LocAI, bilgisayarımdaki belgeleri özetleyebilir misin?",
           "İstanbul'da yağmur yağınca şemsiyemi yanıma alıyorum.",
           "Bugün nasılsın? Biraz sohbet edelim mi?"]
def words(s):
    return re.findall(r"\w+",s.replace("İ","i").replace("I","ı").lower())
def distance(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        new=[i]
        for j,y in enumerate(b,1):
            new.append(min(new[-1]+1,row[j]+1,row[j-1]+(x!=y)))
        row=new
    return row[-1]
sentences=sentences+[ "Sesimi düzgün metne çevirmiyor, daha net çevirsin.", "Bugün seninle yeni bir proje geliştirmek istiyorum.", "Bana yapay zeka hakkında kısa bir açıklama yapar mısın?"]
clips=[httpx.post("http://127.0.0.1:8000/voice/speak",json={"text":s},trust_env=False,timeout=30).raise_for_status().content for s in sentences]
for size in ("base","small"):
    total=0
    start=time.monotonic()
    for wav,s in zip(clips,sentences):
        r=subprocess.run([root/"runtime/whisper/Release/whisper-cli.exe","-m",root/f"models/ggml-{size}-q5_1.bin","-l","tr","-t","4","-ng","-nt","-np","-otxt","-of","-","-f","-"],input=wav,capture_output=True,check=True)
        out=r.stdout.decode().strip()
        total+=distance(words(s),words(out))
        print(size,out,flush=True)
    print(size,total,"errors",round((time.monotonic()-start)/len(clips),2),"s/clip",flush=True)


