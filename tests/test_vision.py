import io
import base64
from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from PIL import Image
import httpx
from backend import vision


class Vision(IsolatedAsyncioTestCase):
    def setUp(self):
        self.app = FastAPI()
        self.app.post("/vision/{mode}")(vision.analyze)
        self.origin = "http://127.0.0.1:8000"
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=self.app),
                                        base_url=self.origin, headers={"origin":self.origin})
        self.addAsyncCleanup(self.client.aclose)

    async def test_reject(self):
        for body in (b"{}",b"[]",b'{"image":"abcdef"}',b'{"image":"YWFh"}'):
            r = await self.client.post("/vision/photo", content=body)
            self.assertEqual(422,r.status_code)
        for path in ["http://localhost","https://example.org"]:
            r=await self.client.post("/vision/ocr",headers={"origin":path})
            self.assertEqual(r.status_code,403)
        with patch.object(vision,"LIMIT",3):
            self.assertEqual((await self.client.post("/vision/photo",content=b"1234")).status_code,413)
        self.assertEqual((await self.client.post("/vision/run")).status_code,422)

    async def test_formats(self):
        for fmt in ["PNG","WEBP","JPEG"]:
            buf=io.BytesIO()
            Image.new("RGB",(2100,350),"blue").save(buf,format=fmt)
            with Image.open(io.BytesIO(base64.b64decode(vision.clean_image(buf.getvalue())))) as im:
                self.assertEqual(im.width,1920)
                self.assertFalse(im.getexif())

    async def test_ocr(self):
        buf=io.BytesIO()
        Image.new("RGB",(64,64),"white").save(buf,format="PNG")
        @asynccontextmanager
        async def active(key):
            self.assertEqual(key,"vision")
            yield
        def reply(req):
            self.assertEqual(req.url.host,"127.0.0.1")
            self.assertNotIn(b"private_question",req.content)
            return httpx.Response(200,json={"choices":[{"message":{"content":"Örnek"},"finish_reason":"stop"}]})
        client=httpx.AsyncClient(transport=httpx.MockTransport(reply))
        with patch.object(vision.lifecycle,"active",active),patch.object(httpx,"AsyncClient",return_value=client):
            r=await self.client.post("/vision/ocr",json={"question":"private_question","image":base64.b64encode(buf.getvalue()).decode()})
            self.assertEqual(r.json()["text"],"Örnek")
