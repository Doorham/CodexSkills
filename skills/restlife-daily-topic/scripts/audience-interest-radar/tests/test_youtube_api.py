from __future__ import annotations

import io
import json
import unittest
import urllib.error
from unittest.mock import patch

from audience_radar.youtube_api import YouTubeAPIError, YouTubeDataAPI


class YouTubeAPITests(unittest.TestCase):
    def test_http_error_never_exposes_key_or_request_url(self) -> None:
        sentinel = "unit-test-secret-sentinel"
        body = io.BytesIO(
            json.dumps({"error": {"errors": [{"reason": "quotaExceeded"}]}}).encode("utf-8")
        )
        error = urllib.error.HTTPError(
            f"https://example.invalid/?key={sentinel}",
            403,
            "Forbidden",
            {},
            body,
        )
        client = YouTubeDataAPI(sentinel, request_pause_seconds=0)
        with patch("urllib.request.urlopen", side_effect=error):
            with self.assertRaises(YouTubeAPIError) as context:
                client._request_json("search", {"part": "snippet"})
        message = str(context.exception)
        self.assertNotIn(sentinel, message)
        self.assertNotIn("example.invalid", message)
        self.assertIn("quotaExceeded", message)


if __name__ == "__main__":
    unittest.main()
