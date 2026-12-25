import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi import FastAPI
import httpx
from docx import Document
from backend import workspace as ws


class Files(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        tmp=self.enterContext(tempfile.TemporaryDirectory())
        self.base=Path(tmp)/"work"
        self.enterContext(patch.object(ws,"BASE",self.base))
        self.confirm=self.enterContext(patch.object(ws,"confirm",return_value=True))
        app=FastAPI()
        app.include_router(ws.router)
        url="http://127.0.0.1:8000"
        self.client=httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url=url,headers={"origin":url})
        self.addAsyncCleanup(self.client.aclose)

    async def submit(self,*steps):
        return await self.client.post("/workspace/run",json={"steps":list(steps)})

    async def test_plan(self):
        steps=[dict(action="mkdir",path="Ders"),
               dict(action="write",path="Ders/Özet.docx",text="Türkçe örnek"),
               dict(action="copy",source="Ders/Özet.docx",path="Yedek.docx"),
               dict(action="move",source="Yedek.docx",path="Ders/Kopya.docx")]
        result=await self.submit(*steps)
        self.assertEqual(len(result.json()["done"]),4)
        self.confirm.assert_called_once()
        self.assertFalse((self.base/"Yedek.docx").exists())
        self.assertEqual(Document(self.base/"Ders/Kopya.docx").paragraphs[0].text,"Türkçe örnek")
        self.assertEqual(len((await self.client.post("/workspace/list")).json()["items"]),3)

    async def test_denied(self):
        self.confirm.return_value=False
        result=await self.submit(dict(action="mkdir",path="İptal"))
        self.assertEqual(result.json()["done"],[])
        self.assertFalse(self.base.exists())
        for route in ["list","run"]:
            r=await self.client.post("/workspace/"+route,json={"steps":[{"action":"open"}]},headers={"origin":"https://example.org"})
            self.assertEqual(r.status_code,403)

    async def test_restricted(self):
        for path in ["../file.txt","C:/foo.txt","a\\..\\b.md","/test.md","NUL.txt","con.txt",
                     ".git/config.txt","a.txt:b.txt","evil.cmd","x.exe","dir./x.txt","a\u202eb.txt"]:
            with self.subTest(path=path):
                r=await self.submit(dict(action="write",path=path,text="data"))
                self.assertEqual(r.status_code,422)
        self.assertEqual((await self.submit(*[{"action":"open"}]*6)).status_code,422)
        self.confirm.assert_not_called()

    async def test_non_destructive(self):
        task=dict(action="write",path="A.txt",text="ilk")
        r=await self.submit(task,dict(task,text="ikinci"),dict(action="mkdir",path="Son"))
        self.assertEqual(len(r.json()["done"]),1)
        self.assertFalse((self.base/"Son").exists())
        self.assertEqual((self.base/"A.txt").read_text(encoding="utf8"),"ilk")
        os.link(self.base/"A.txt",self.base/"link.txt")
        r=await self.submit(dict(action="copy",source="link.txt",path="B.txt"))
        self.assertEqual(r.json()["done"],[])
        self.assertFalse((self.base/"B.txt").exists())
