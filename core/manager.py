"""Local task planning. No tools, desktop commands or network services."""
import re
from core import activity
from core import routing, lifecycle, model, recall

ROLES = {
    "Sohbet": ("general",""),
    "Belge": ("general",""),
    "Planlama": ("general","Hedefi, sıralı adımları ve kontrol noktalarını belirt."),
    "Veri analizi": ("reason","Verilen değerleri ve birimleri doğrula. Eksik verileri uydurma."),
    "Mantık": ("reason","Varsayımları ve sonucu kısa, doğrulanabilir bir gerekçeyle açıkla."),
    "Matematik": ("reason","Sonucu kontrol et. Gerekirse formülü ve birimleri göster."),
    "Kodlama": ("code","Kullanılabilir kod ve uygun bir test örneği ver."),
}


def classify(question, history):
    text = routing.normalize(question).strip()
    key = routing.choose(question, history)
    if key == "code" and routing.CODE.search(text):
        return "Kodlama"
    if re.search(r"\b(veri(leri[nmi]*| seti)? analiz\w*|istatistik\w*|ortalama\w*|medyan\w*|standart sapma|csv|tabloyu incele|verileri yorumla)\b",text):
        return "Veri analizi"
    if re.search(r"\b(planla\w*|plan (yap|hazirla|olustur)|plani\w* (yap|hazirla|olustur|cikar)|yol haritasi|takvim olustur)\b",text):
        return "Planlama"
    if re.search(r"\b(mantik\w*|muhakeme\w*|akil yurut\w*|bilmece\w*|cikarim yap)\b",text):
        return "Mantık"
    return {"general":"Sohbet","reason":"Matematik","code":"Kodlama"}[key]


def plan(data, history):
    parts = [data.message]
    if not data.documents and data.model == "auto" and not any(x in data.message for x in ('"', '“', chr(96))):
        split = re.split(r"(?i)(?<!\s)[,;.]?\s+\b(?:ardından|ardindan|daha sonra|sonra)\b[,:]?\s+", data.message, maxsplit=1)
        if len(split)==2 and all(s.strip() for s in split):
            roles = [classify(q, []) for q in split]
            if roles[0]!=roles[1] and 'Sohbet' not in roles:
                parts = split
    steps = []
    for q in parts:
        role = "Belge" if data.documents else classify(q,history)
        key = ROLES[role][0] if data.model=="auto" else data.model
        steps.append(dict(task=role, model_key=key, model_name=routing.NAMES[key], question=q))
    return steps


async def run(old,data,stream):
    memory, recalled = recall.context(data)
    steps = plan(data,old)
    first = ""
    clipped = False
    for i,step in enumerate(steps):
        key,role = step["model_key"],step["task"]
        yield dict(step, recalled=recalled, index=i+1, total=len(steps), manual=data.model!="auto")
        prompt = step["question"]
        if i:
            prompt = "Önceki görev ve yanıtı (bağlam):\n"+steps[0]["question"]+"\n"+first+"\nŞimdi yalnızca şu görevi tamamla:\n"+prompt
        async with activity.inference(key, f"{role} · {i+1}/{len(steps)}"):
            async for item in model.events(old,prompt,stream,data.documents,key,ROLES[role][1]+memory):
                if isinstance(item,str):
                    yield item
                else:
                    history,truncated = item
                    clipped |= truncated
        if len(steps)>1 and i==0:
            first = history[-1]["content"].strip()
            if stream:
                yield "\n\n---\n\n"
    if first:
        history[-2]["content"] = data.message
        history[-1]["content"] = first+"\n\n---\n\n"+history[-1]["content"]
    yield history,clipped
