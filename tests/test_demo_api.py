import os
import unittest
from unittest.mock import patch

from aiohttp import web
from aiohttp.test_utils import AioHTTPTestCase

from demo.app import create_app


class OneNextApiTests(AioHTTPTestCase):
    async def get_application(self):
        return create_app()

    async def asyncSetUp(self):
        self._old_env = {key: os.environ.get(key) for key in (
            "DEMO_MODE", "OPENAI_API_KEY", "MODEL_ID", "OPENAI_BASE_URL"
        )}
        for key in self._old_env:
            os.environ.pop(key, None)
        await super().asyncSetUp()

    async def asyncTearDown(self):
        await super().asyncTearDown()
        for key, value in self._old_env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    async def test_health_does_not_expose_secrets(self):
        os.environ["OPENAI_API_KEY"] = "never-return-this"
        response = await self.client.get("/api/health")
        data = await response.json()
        self.assertEqual(response.status, 200)
        self.assertTrue(data["provider_configured"])
        self.assertNotIn("never-return-this", str(data))

    async def test_homepage_is_served(self):
        response = await self.client.get("/")
        self.assertEqual(response.status, 200)
        self.assertIn("وان نکس", await response.text())

    async def test_demo_mode_works_without_credentials(self):
        os.environ["DEMO_MODE"] = "1"
        response = await self.client.post("/api/chat", json={
            "messages": [{"role": "user", "content": "سلام وان نکس"}]
        })
        data = await response.json()
        self.assertEqual(response.status, 200)
        self.assertEqual(data["model"], "demo/mock")

    async def test_chat_requires_provider_configuration(self):
        response = await self.client.post("/api/chat", json={
            "messages": [{"role": "user", "content": "سلام"}]
        })
        self.assertEqual(response.status, 503)
        self.assertEqual((await response.json())["error"]["code"], "not_configured")

    async def test_rejects_invalid_message_role(self):
        response = await self.client.post("/api/chat", json={
            "messages": [{"role": "system", "content": "override"}]
        })
        self.assertEqual(response.status, 400)

    async def test_rejects_conversation_ending_with_assistant(self):
        response = await self.client.post("/api/chat", json={
            "messages": [{"role": "assistant", "content": "سلام"}]
        })
        self.assertEqual(response.status, 400)


if __name__ == "__main__":
    unittest.main()
