import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4
from fastapi import HTTPException
from core import store


class Storage(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(patch.object(store, "DB", Path(tmp.name)/"test.sqlite3"))
        store.initialize()

    def test_archive_survives_trim(self):
        sid = uuid4()
        for text in ["ilk", "son"]:
            store.append(sid, [{"content": text}, {"content": "yanıt"}])
        store.initialize()
        self.assertEqual(len(store.history(sid)), 2)
        self.assertEqual(len(store.history(sid, full=True)), 4)
        self.assertEqual(store.titles()[0]["title"], "ilk")
        store.remove(sid)
        self.assertEqual(store.titles(), [])

    def test_notes(self):
        key = store.change("sarı")["id"]
        store.change("yeşil",key)
        with self.assertRaises(HTTPException):
            store.change("a"*1000)
        store.initialize()
        self.assertEqual(store.notes(),[{"id":key,"text":"yeşil"}])
        store.change(key=key)
        self.assertEqual(store.notes(),[])
