from unittest import TestCase
from unittest.mock import patch
from fastapi import FastAPI
import httpx
from unittest import IsolatedAsyncioTestCase
from backend import automation as a


class Automation(IsolatedAsyncioTestCase):
    async def test_policy(self):
        app = FastAPI()
        app.include_router(a.router)
        url = "http://127.0.0.1:8000"
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url=url) as c:
            with patch.object(a,"confirm",return_value=False) as confirm, patch.object(a.subprocess,"Popen") as start:
                async def post(**data):
                    return await c.post("/automation/open",json=data)
                self.assertEqual((await post(action="calculator")).status_code,403)
                c.headers["Origin"]=url
                self.assertEqual((await post(action="other")).status_code,422)
                self.assertEqual((await post(action="folder",path="C:/")).status_code,422)
                confirm.assert_not_called()
                self.assertIn("iptal",(await post(action="folder")).json()["message"])
                start.assert_not_called()
                confirm.return_value=True
                for key,(_,args) in a.ACTIONS.items():
                    self.assertTrue(args[0].is_file())
                    self.assertEqual((await post(action=key)).status_code,200)
                    start.assert_called_with(args,cwd=a.WIN,shell=False)
                self.assertEqual(start.call_count,3)
