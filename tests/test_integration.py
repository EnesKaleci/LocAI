import uuid
import unittest
import httpx


class Integration(unittest.TestCase):
    def test_local_document_chat(self):
        with httpx.Client(base_url="http://127.0.0.1:8000", trust_env=False, timeout=100) as c:
            marker = uuid.uuid4().hex[:8]
            filename = "m10-"+marker+".txt"
            doc = c.post("/documents",params={"name":filename},
                         content=f"Deneme {marker}. Kardelen projesinin teslim yılı 2042.".encode()).raise_for_status().json()
            try:
                result = c.post("/chat",json={"documents":[doc["id"]],
                    "message":"Kardelen projesinin teslim yılı nedir?"}).raise_for_status().json()
                path = "/sessions/"+result["session_id"]
                try:
                    self.assertIn("2042",result["answer"])
                    self.assertIn(filename,result["answer"])
                    self.assertEqual(c.get(path).json()[-1]["content"],result["answer"])
                finally:
                    c.delete(path).raise_for_status()
            finally:
                c.delete("/documents/"+str(doc["id"])).raise_for_status()

    def test_invalid_audio_and_origin(self):
        with httpx.Client(base_url="http://127.0.0.1:8000",trust_env=False) as c:
            self.assertEqual(c.post("/voice/listen",content=bytes(16000)).status_code,422)
            self.assertEqual(c.get("/sessions",headers={"Origin":"https://example.org"}).status_code,403)

