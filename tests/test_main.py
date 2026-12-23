import asyncio
import unittest
from unittest.mock import patch

import httpx

from app import main


class ChatSecurityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.token_patch = patch.object(main, "AI_INTERNAL_TOKEN", "synthetic-internal-token")
        self.token_patch.start()

    def tearDown(self) -> None:
        self.token_patch.stop()

    def test_chat_rejects_missing_internal_token(self) -> None:
        response = asyncio.run(self.post(
            "/chat",
            json={"message": "synthetic message", "language": "fr", "consent": True},
        ))

        self.assertEqual(response.status_code, 401)

    def test_chat_requires_explicit_consent_before_processing(self) -> None:
        response = asyncio.run(self.post(
            "/chat",
            headers={"X-AI-TOKEN": "synthetic-internal-token"},
            json={"message": "synthetic message", "language": "fr", "consent": False},
        ))

        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["detail"], "Explicit consent is required")

    async def post(self, path: str, **kwargs: object) -> httpx.Response:
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=main.app),
            base_url="http://synthetic.test",
        ) as client:
            return await client.post(path, **kwargs)


if __name__ == "__main__":
    unittest.main()
