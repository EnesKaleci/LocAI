import unittest
import httpx
from uuid import uuid4

class CoreTest(unittest.TestCase):
    def setUp(self):
        self.c = httpx.Client(base_url="http://127.0.0.1:8000", trust_env=False, timeout=120)
        self.addCleanup(self.c.close)

    def ask(self, message, sid=None):
        r = self.c.post("/chat", json={"message":message,"session_id":sid})
        self.assertEqual(r.status_code, 200, r.text)
        data = r.json()
        if not sid:
            self.addCleanup(self.c.delete, "/sessions/"+data["session_id"])
        print(data["answer"][:150])
        return data

    def test_validation(self):
        self.assertEqual(self.c.get("/health").status_code, 200)
        self.assertEqual(self.c.get("/health",headers={"Origin":"https://example.org"}).status_code,403)
        for obj in [{"message":" "},{"message":"a","role":"system"}]:
            self.assertEqual(self.c.post("/chat",json=obj).status_code,422)
        self.assertEqual(self.c.post("/chat",json={"message":" elma"*2000+" dünya"*300}).status_code,413)

    def test_memory(self):
        codes = ["Lale-47","Kiraz-92"]
        ids = [self.ask(f"Bu sohbetin kodu {code}. Sadece tamam yaz.")["session_id"] for code in codes]
        self.assertNotEqual(*ids)
        for code,sid in zip(codes,ids):
            self.assertIn(code,self.ask("Bu sohbetin kodu neydi? Sadece kodu yaz.",sid)["answer"])
            self.assertEqual(self.c.delete("/sessions/"+sid).status_code,200)
            self.assertEqual(self.c.post("/chat",json={"message":"test","session_id":sid}).status_code,404)

    def test_trim(self):
        msg = "Sadece tamam yaz. " + "Bu bir deneme. "*520
        first = self.ask(msg)
        self.assertEqual(self.ask(msg,first["session_id"])["removed_turns"],1)

if __name__=="__main__":
    unittest.main()
