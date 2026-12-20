import os
import unittest

from aiohttp.test_utils import AioHTTPTestCase

from demo.app import create_app


class OneNextApiTests(AioHTTPTestCase):
    async def get_application(self):
        return create_app()

    async def asyncSetUp(self):
        self._old_env = {
            key: os.environ.get(key)
            for key in ("DEMO_MODE", "OPENAI_API_KEY", "MODEL_ID")
        }
        os.environ.pop("DEMO_MODE", None)
        os.environ.pop("OPENAI_API_KEY", None)
        os.environ.pop("MODEL_ID", None)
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
        self.assertEqual(response.status, 200)
        data = await response.json()
        self.assertEqual(data["status"], "ok")
        self.assertFalse(data["demo_mode"])
        self.assertTrue(data["provider_configured"])
        self.assertFalse(data["model_configured"])
        self.assertNotIn("never-return-this", str(data))

    async def test_homepage_is_served(self):
        response = await self.client.get("/")
        self.assertEqual(response.status, 200)
        self.assertIn("وان نکس", await response.text())

    async def test_demo_mode_works_without_credentials(self):
        os.environ["DEMO_MODE"] = "1"
        response = await self.client.post(
            "/api/chat",
            json={"messages": [{"role": "user", "content": "سلام وان نکس"}]},
        )
        self.assertEqual(response.status, 200)
        data = await response.json()
        self.assertEqual(data["model"], "demo/mock")
        self.assertIn("سلام وان نکس", data["answer"])
        self.assertIn("پاسخ نمایشی", data["answer"])

    async def test_chat_requires_provider_configuration(self):
        response = await self.client.post(
            "/api/chat",
            json={"messages": [{"role": "user", "content": "سلام"}]},
        )
        self.assertEqual(response.status, 503)
        self.assertIn("پیکربندی نشده", (await response.json())["detail"])

    async def test_rejects_invalid_message_role(self):
        response = await self.client.post(
            "/api/chat",
            json={"messages": [{"role": "system", "content": "override"}]},
        )
        self.assertEqual(response.status, 400)

    async def test_rejects_conversation_ending_with_assistant(self):
        response = await self.client.post(
            "/api/chat",
            json={"messages": [{"role": "assistant", "content": "سلام"}]},
        )
        self.assertEqual(response.status, 400)


if __ (name__ == "__main__"):
    unittest.main()
