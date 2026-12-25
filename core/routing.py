"""Deterministic offline routing. Only the user's own messages affect selection."""
import re
import unicodedata
from typing import Literal

Choice = Literal["auto", "general", "code", "reason"]
FILES = {
    "vision":"Qwen3VL-2B-Instruct-Q8_0.gguf",
    "general":"Qwen3-8B-Q4_K_M.gguf",
    "code":"qwen2.5-coder-7b-instruct-q4_k_m.gguf",
    "reason":"DeepSeek-R1-Distill-Qwen-7B-Q4_K_M.gguf",
}
NAMES = {"vision":"Qwen3-VL 2B","general":"Qwen3 8B","code":"Qwen2.5 Coder 7B","reason":"DeepSeek R1 · Qwen 7B"}


def normalize(text):
    return "".join(c for c in unicodedata.normalize("NFD",text.casefold().replace("ı","i"))
                   if not unicodedata.combining(c))


CODE = re.compile(r"\b(python|javascript|typescript|java|html|css|sql|mysql|postgresql|rust|golang|react|node\.?js|"
                  r"fastapi|powershell|bash|php|dockerfile|git|regex|debug|traceback|syntaxerror|typeerror|"
                  r"programlama|yazilim\w*|kodla\w*|kod|kodu\w*|koda|kodda\w*|kodlar\w*|fonksiyon\w*|"
                  r"algoritma\w*|betik\w*|program (yaz|yap|gelistir)|uygulama (yaz|gelistir)|script|hata ayikla|web sitesi (yap|gelistir|olustur)|code|implement|refactor)\b"
                  r"|\bc(?:\+\+|#)|```|\bdef \w+\(|\bselect .+ from ")
MATH = re.compile(r"\b(matematik\w*|denklem\w*|integral\w*|turev\w*|ispat\w*|kanitla\w*|teorem\w*|"
                  r"mantik\w*|muhakeme\w*|akil yurut\w*|olasilik\w*|ihtimal\w*|kombinasyon\w*|"
                  r"permutasyon\w*|geometri\w*|hesapla\w*|problem\w* coz\w*|karekok\w*|"
                  r"yuzde\w*|carpi\w*|arti|eksi|toplami|bolu|kac (elma|lira|tl|km|saat|tane)|"
                  r"prove|solve|equation|probability|reasoning)\b|\d\s*[+*/×÷^=]\s*\d|(?<!\d)(?!\d{4}-\d{2}-\d{2})\d+\s*-\s*\d+(?![-\d])|\d\s*x\s*\d|"
                  r"\d.*\b(kac|kactir|nedir|kalir|eder|bul)\b|\b[xyz]\s*[+\-*/^=]\s*\d")
FOLLOW = re.compile(r"^(bunu|buna|bunun|peki|ayni|devam|bir de|simdi|daha|tekrar|duzelt|neden|"
                    r"ornek|satir|hata|acikla|adim adim|optimize|test et|biraz daha|kisalt|detaylandir|"
                    r"continue|fix|explain|make it)\b")


def choose(question, history=(), documents=(), preference="auto"):
    if preference != "auto":
        return preference
    if documents:
        return "general"
    text = normalize(question).strip()
    if re.search(r"\b(posta kodu|indirim kodu|dogrulama kodu|renk kodu|sohbetin kodu|kayit kodu|"
                 r"hatirla\w*|sadece kodu soyle|kodum|kodu neydi|kod adi)\b",text):
        return "general"
    if CODE.search(text):
        return "code"
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b","tarih",text)
    if MATH.search(text):
        return "reason"
    if FOLLOW.search(text) and history:
        return history[-1].get("model_key","general")
    return "general"
