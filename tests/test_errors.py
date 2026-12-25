import unittest
from unittest.mock import patch, AsyncMock
import httpx
from fastapi import HTTPException
from core.model import generate


class Failures(unittest.IsolatedAsyncioTestCase):
    async def test_errors(self):
        for error, code in [(httpx.ConnectError("offline"),503),
                            (httpx.ReadTimeout("slow"),504),(ValueError(),502)]:
            with patch.object(httpx.AsyncClient,"post",AsyncMock(side_effect=error)):
                with self.assertRaises(HTTPException) as caught:
                    await generate([], "Merhaba")
                self.assertEqual(caught.exception.status_code,code)
