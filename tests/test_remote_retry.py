import asyncio
import os
import tempfile
import unittest
from unittest.mock import AsyncMock, patch

_TMP = tempfile.mkdtemp(prefix="btv-retry-test-")
os.environ.setdefault("DJJ_DATA", _TMP)
os.environ.setdefault("BTV_DATA", _TMP)

import httpx

from api import server


class FakeResponse:
    def __init__(self, status=200, content_type="application/json", payload=None, url="https://example.invalid/api"):
        self.status_code = status
        self.headers = {"content-type": content_type}
        self.url = url
        self._payload = payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise httpx.HTTPStatusError("bad status", request=None, response=None)

    def json(self):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload

    @property
    def text(self):
        return self._payload if isinstance(self._payload, str) else ""


class RemoteRetryTests(unittest.IsolatedAsyncioTestCase):
    async def test_invalid_json_response_is_refetched(self):
        bad = FakeResponse(payload=ValueError("not json"))
        good = FakeResponse(payload={"url": "https://cdn.example/video.mp4", "title": "演示"})
        with patch.object(server.http_client, "get", new=AsyncMock(side_effect=[bad, good])) as get:
            result = await server._fetch_remote("https://api.example/random")
        self.assertEqual(get.await_count, 2)
        self.assertIsNotNone(result)
        self.assertEqual(result["name"], "演示")

    async def test_html_response_skips_json_retry(self):
        html = FakeResponse(content_type="text/html", payload='<video src="https://cdn.example/a.mp4"></video>')
        with patch.object(server.http_client, "get", new=AsyncMock(return_value=html)) as get:
            result = await server._fetch_remote("https://api.example/page")
        self.assertEqual(get.await_count, 1)
        self.assertIsNotNone(result)
        self.assertEqual(result["name"], "热舞视频")


if __name__ == "__main__":
    unittest.main()
