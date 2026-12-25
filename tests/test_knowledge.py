import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from docx import Document
from fastapi import HTTPException
from core import knowledge as kb, store


class Library(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(patch.object(store, "DB", Path(tmp.name)/"kb.sqlite3"))
        store.initialize()
        kb.initialize()

    def test_word_table(self):
        data = io.BytesIO()
        doc = Document()
        doc.add_table(rows=1,cols=1).cell(0,0).text="İzmir bütçesi 45 lira."
        doc.save(data)
        key = kb.ingest("tablo.docx",data.getvalue())["id"]
        self.assertIn("45",kb.retrieve("İZMİR",[key])[0]["content"])

    def test_scope_and_delete(self):
        first = kb.ingest("a.txt",b"Mercan renkleri")["id"]
        other = kb.ingest("b.txt",b"Atlas renkleri")["id"]
        self.assertFalse(kb.retrieve("Mercan",[other]))
        self.assertEqual(kb.retrieve("Mercan",[first])[0]["name"],"a.txt")
        with self.assertRaises(HTTPException):
            kb.ingest("c.txt",b"Atlas renkleri")
        kb.delete(first)
        self.assertEqual(len(kb.documents()),1)
        with self.assertRaises(HTTPException):
            kb.retrieve("Mercan",[first])

    def test_summary_and_invalid(self):
        key = kb.ingest("a.txt",b"Satir "*1800+b"Son.")["id"]
        rows = kb.retrieve("Özetle",[key])
        self.assertEqual(len(rows),4)
        self.assertIn("Son.",rows[-1]["content"])
        with self.assertRaises(HTTPException):
            kb.ingest("eksik.pdf",b"bad")
