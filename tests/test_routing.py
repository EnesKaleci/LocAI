import unittest
from core.routing import choose

class Routing(unittest.TestCase):
    def test_intent(self):
        for key, messages in {
            "code":["Python ile karekök hesapla","C# ile uygulama yaz","SQL sorgusu","Bir web sitesi yap","Kodumu düzelt","C++ örneği"],
            "reason":["2+2 kaç eder?", "Bir denklem çöz", "Olasılık nedir?", "12 çarpı 5", "Bu mantık sorusunu çöz", "50 - 12"],
            "general":["Bu sohbetin kodu neydi?", "Merhaba!", "Ankara'nın posta kodu", "2026-12-25 hangi gün?", "Ay neden parlar?"],
        }.items():
            for message in messages:
                with self.subTest(message=message):
                    self.assertEqual(choose(message),key)

    def test_context(self):
        old = [{"role":"assistant","content":"denklem","model_key":"code"}]
        self.assertEqual(choose("Bunu hızlandır",old),"code")
        self.assertEqual(choose("Bir şiir yaz",old),"general")
        self.assertEqual(choose("Python",old,[12]),"general")
        self.assertEqual(choose("Python",old,[12],"reason"),"reason")

