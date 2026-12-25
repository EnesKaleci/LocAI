from types import SimpleNamespace
from unittest import TestCase
from core.manager import plan

class Manager(TestCase):
    def roles(self,text,model='auto',docs=()):
        return [(s['task'],s['model_key']) for s in plan(SimpleNamespace(message=text,model=model,documents=docs),[])]
    def test_intent(self):
        for text,role in [('Merhaba','Sohbet'),('Mantık sorusu','Mantık'),('Python kodu yaz','Kodlama'),('2+2 kaç?','Matematik'),('Ortalama hesapla','Veri analizi'),('Ders planı hazırla','Planlama')]:
            self.assertEqual(self.roles(text)[0][0],role)
    def test_chain(self):
        text='12 çarpı 8 hesapla, ardından Python kodunu yaz'
        self.assertEqual(self.roles(text),[('Matematik','reason'),('Kodlama','code')])
        self.assertEqual(self.roles(text,docs=[1]),[('Belge','general')])
        self.assertEqual(len(self.roles(text,'general')),1)
        self.assertEqual(len(self.roles('"'+text+'"')),1)
