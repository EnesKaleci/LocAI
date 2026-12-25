"""Local desktop tasks. No command lines or filesystem targets from the client."""
import ctypes
from datetime import datetime
import os
from pathlib import Path
import re
import subprocess
import threading
import time
import winreg

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, model_validator
import psutil
from backend.automation import ACTIONS, WIN, ROOT, prompt_lock

router = APIRouter(prefix="/automation")
LOCAL = Path(os.environ["LOCALAPPDATA"])
APPS = {**ACTIONS,
    "chrome": ("Google Chrome", [Path(os.environ["ProgramFiles"])/"Google/Chrome/Application/chrome.exe"]),
    "discord": ("Discord", [LOCAL/"Discord/Update.exe","--processStart","Discord.exe"]),
    "spotify": ("Spotify", [WIN/"explorer.exe",r"shell:AppsFolder\SpotifyAB.SpotifyMusic_zpdnekdrzrea0!Spotify"]),
    "steam": ("Steam", [Path(os.environ["ProgramFiles(x86)"])/"Steam/steam.exe"]),
    "epic": ("Epic Games", [LOCAL/"Epic Games/Launcher/EpicGamesLauncher.exe"]),
}
GAMES = {
    "cs2": ("Counter-Strike 2","steam://rungameid/730"),
    "ready": ("Ready or Not","steam://rungameid/1144200"),
    "construction": ("Construction Simulator","steam://rungameid/1273400"),
    "fortnite": ("Fortnite","com.epicgames.launcher://apps/fn:4fe75bbc5a674f4f9b356b5c90567da5:Fortnite?action=launch"),
}
LABELS = {k:v[0]+" aç" for k,v in {**APPS,**GAMES}.items()}
LABELS.update(up="Sesi 10 puan artır",down="Sesi 10 puan azalt",mute="Sesi kapat",
    unmute="Sessizden çıkar",volume="Ses düzeyi",stats="Donanım durumunu oku",
    shot="Tüm ekranları PNG olarak screenshots içine kaydet",
    search="Dosya ve klasör adı ara",shutdown="Bilgisayarı kapat",restart="Bilgisayarı yeniden başlat")
POWER = {"shutdown":"/s","restart":"/r"}


class Step(BaseModel):
    model_config = ConfigDict(extra="forbid",strict=True)
    action: str
    value: int | str | None = None

    @model_validator(mode="after")
    def validate_step(self):
        if self.action not in LABELS:
            raise ValueError("Geçersiz işlem")
        if self.action=="volume":
            if type(self.value)!=int or not 0<=self.value<=100:
                raise ValueError("0–100 arası ses düzeyi gerekli")
        elif self.action=="search":
            if not isinstance(self.value,str) or not re.fullmatch(r"[\w .()\-]{2,80}",self.value) or not self.value.strip(" ."):
                raise ValueError("Geçersiz ad")
        elif self.value is not None:
            raise ValueError("Parametre kabul edilmez")
        return self

    def label(self):
        suffix = f" %{self.value}" if self.action=="volume" else f" «{self.value}»" if self.action=="search" else ""
        return LABELS[self.action]+suffix


class Plan(BaseModel):
    model_config = ConfigDict(extra="forbid")
    steps: list[Step] = Field(min_length=1,max_length=5)

    @model_validator(mode="after")
    def separate_power(self):
        if len(self.steps)>1 and any(s.action in POWER for s in self.steps):
            raise ValueError("Güç işlemi tek başına yapılır")
        return self


def origin(request):
    if request.headers.get("origin")!="http://127.0.0.1:8000":
        raise HTTPException(403,"Yerel arayüz gerekli.")


def approve(plan):
    lines=[f"{i}. {s.label()}" for i,s in enumerate(plan.steps,1)]
    if plan.steps[0].action in POWER:
        lines.append("Çalışmanı kaydet. 30 saniye sonra uygulanır. Arayüzden iptal edebilirsin.")
    return ctypes.windll.user32.MessageBoxW(None,"\n".join(lines)+"\n\nOnaylıyor musun?",
        "LocAI • Bilgisayar",0x50124)==6


def stats():
    mem=psutil.virtual_memory()
    disk=psutil.disk_usage(str(ROOT))
    result=(f"İşlemci kullanımı yüzde {round(psutil.cpu_percent(.35))}. "
            f"Boş RAM {mem.available/2**30:.1f} GB. C diskinde {disk.free/2**30:.0f} GB boş.")
    try:
        values=subprocess.check_output([WIN/"System32/nvidia-smi.exe",
            "--query-gpu=utilization.gpu,temperature.gpu,memory.free","--format=csv,noheader,nounits"],
            timeout=5,creationflags=subprocess.CREATE_NO_WINDOW,text=True)
        gpu,temp,free=values.splitlines()[0].split(", ")
        result+=f" Ekran kartı kullanımı yüzde {gpu}, sıcaklığı {temp} derece. Boş video belleği {free} MB."
    except (OSError,subprocess.SubprocessError,ValueError,IndexError):
        result+=" Ekran kartı bilgisi alınamadı."
    return result


def audio(step):
    import comtypes
    from pycaw.pycaw import AudioUtilities
    comtypes.CoInitialize()
    try:
        endpoint=AudioUtilities.GetSpeakers().EndpointVolume
        if step.action in ("mute","unmute"):
            endpoint.SetMute(int(step.action=="mute"),None)
        else:
            level=step.value if step.action=="volume" else round(endpoint.GetMasterVolumeLevelScalar()*100)+(10 if step.action=="up" else -10)
            endpoint.SetMasterVolumeLevelScalar(max(0,min(100,level))/100,None)
        return "Ses seviyesi yüzde "+str(round(endpoint.GetMasterVolumeLevelScalar()*100))+(". Sessiz." if endpoint.GetMute() else ".")
    finally:
        comtypes.CoUninitialize()


def search(query):
    roots=[ROOT,Path.home()/"Downloads",Path.home()/"Documents",Path.home()/"Desktop"]
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as reg:
        for key in ["Desktop","Personal","{374DE290-123F-4565-9164-39C4925E467B}"]:
            try:
                roots.append(Path(os.path.expandvars(winreg.QueryValueEx(reg,key)[0])))
            except OSError:
                pass
    def norm(s):
        return s.lower().replace("ı","i").replace("i̇","i")
    hits=[]
    deadline=time.monotonic()+6
    for root in dict.fromkeys(roots):
        if not root.is_absolute() or str(root).startswith("\\\\") or not root.is_dir():
            continue
        for path,dirs,files in os.walk(root):
            dirs[:]=[d for d in dirs if not d.startswith(".") and d not in {"node_modules","runtime","models","__pycache__"} and not (Path(path)/d).is_junction() and not (Path(path)/d).is_symlink()]
            for name in dirs+files:
                if norm(query) in norm(name):
                    hits.append(str(Path(path)/name))
                    if len(hits)>=15:
                        return hits,"İlk 15 eşleşme gösteriliyor."
            if time.monotonic()>deadline:
                return hits,"Arama süresi doldu. Kısmi sonuçlar gösteriliyor."
    return hits,f"{len(hits)} eşleşme bulundu."


def execute(step):
    key=step.action
    if key in APPS:
        subprocess.Popen(APPS[key][1],cwd=WIN,shell=False)
    elif key in GAMES:
        os.startfile(GAMES[key][1])
    elif key=="stats":
        return stats()
    elif key=="shot":
        from PIL import ImageGrab
        dest=ROOT/"screenshots"/datetime.now().strftime("LocAI-%Y%m%d-%H%M%S-%f.png")
        dest.parent.mkdir(exist_ok=True)
        time.sleep(.5)
        ImageGrab.grab(all_screens=True).save(dest)
        return f"Ekran görüntüsü kaydedildi. {dest}"
    elif key=="search":
        hits,msg=search(step.value)
        return "\n".join([msg,*hits])
    elif key in POWER:
        return schedule(key)
    else:
        return audio(step)
    return f"{LABELS[key]} isteği iletildi."


power_lock=threading.Lock()
pending=None


def fire(job):
    global pending
    with power_lock:
        if pending is not job:
            return
        pending=None
        subprocess.Popen([WIN/"System32/shutdown.exe",POWER[job["key"]],"/t","0"],
                         creationflags=subprocess.CREATE_NO_WINDOW)


def schedule(key):
    global pending
    with power_lock:
        if pending:
            raise HTTPException(409,"Zaten bir geri sayım var.")
        job={"key":key,"end":time.monotonic()+30}
        timer=threading.Timer(30,fire,args=(job,))
        timer.daemon=True
        job["timer"]=timer
        pending=job
        timer.start()
    return "30 saniyelik geri sayım başladı."


@router.get("/power")
def countdown():
    with power_lock:
        return {"action":pending["key"],"seconds":max(0,round(pending["end"]-time.monotonic()))} if pending else {}


@router.post("/cancel")
def cancel(request:Request):
    global pending
    origin(request)
    with power_lock:
        if pending:
            pending["timer"].cancel()
            pending=None
            return {"message":"Geri sayım iptal edildi."}
        return {"message":"Etkin geri sayım yok."}


@router.post("/run")
def run(plan:Plan,request:Request):
    origin(request)
    if not prompt_lock.acquire(False):
        raise HTTPException(409,"Önce açık onay penceresini yanıtla.")
    try:
        if not approve(plan):
            return {"message":"İşlem iptal edildi."}
        results=[]
        for step in plan.steps:
            try:
                results.append(execute(step))
            except HTTPException:
                raise
            except Exception:
                results.append(step.label()+" işlemi başarısız. Kalan adımlar durduruldu.")
                break
        return {"message":"\n".join(results)}
    finally:
        prompt_lock.release()


