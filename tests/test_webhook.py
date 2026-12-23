import unittest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from sl_bus_bot import main as main_module


class WebhookTests(unittest.TestCase):
    def setUp(self):
        main_module.rate_limiter.reset()
        self.client = TestClient(main_module.app)

    def test_health_check(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json(), {"status": "ok"})

    def test_rejects_invalid_secret(self):
        with patch.object(main_module, "WEBHOOK_SECRET", "expected-secret"):
            res = self.client.post(
                "/webhook",
                headers={"X-Telegram-Bot-Api-Secret-Token": "wrong"},
                json={"message": {"chat": {"id": 1}, "from": {"id": 1}, "text": "hi"}},
            )
        self.assertEqual(res.status_code, 403)

    def test_start_command_sends_welcome(self):
        send_mock = AsyncMock()
        with (
            patch.object(main_module, "WEBHOOK_SECRET", "secret"),
            patch.object(main_module, "send_telegram_message", send_mock),
        ):
            res = self.client.post(
                "/webhook",
                headers={"X-Telegram-Bot-Api-Secret-Token": "secret"},
                json={"message": {"chat": {"id": 42}, "from": {"id": 7}, "text": "/start"}},
            )
        self.assertEqual(res.status_code, 200)
        send_mock.assert_awaited_once()
        args, kwargs = send_mock.call_args
        self.assertEqual(args[0], 42)
        self.assertIn("Welcome to SL Bus Time Bot", args[1])
        self.assertIn("reply_markup", kwargs)

    def test_length_guardrail(self):
        send_mock = AsyncMock()
        with (
            patch.object(main_module, "WEBHOOK_SECRET", "secret"),
            patch.object(main_module, "send_telegram_message", send_mock),
        ):
            res = self.client.post(
                "/webhook",
                headers={"X-Telegram-Bot-Api-Secret-Token": "secret"},
                json={"message": {"chat": {"id": 42}, "from": {"id": 7}, "text": "a" * 201}},
            )
        self.assertEqual(res.status_code, 200)
        send_mock.assert_awaited_once_with(42, "Please keep your question under 200 characters.")


if __name__ == "__main__":
    unittest.main()
