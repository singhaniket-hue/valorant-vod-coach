import unittest
from unittest.mock import Mock, patch

import gemini_review as neon


def reply(reason, text, token=None, model="gemini-4-neon"):
    candidate = {"finishReason": reason, "content": {"parts": [
        {"thought": True, "text": "ignored"}, {"text": text}]}}
    if token:
        candidate["continuationToken"] = token
    response = Mock(status_code=200)
    response.json.return_value = {"modelVersion": model, "candidates": [candidate]}
    return response


@patch.dict("os.environ", {"VOD_GEMINI_API_KEY": "offline-test"})
class NeonTests(unittest.TestCase):
    def test_continuations(self):
        for reason in ["MAX_TOKENS", "CONTINUATION"]:
            calls = []

            def send(url, headers, json, **kwargs):
                self.assertTrue(url.endswith("/gemini-4-neon:generateContent"))
                cfg = json["generationConfig"]
                self.assertEqual(cfg["thinkingConfig"]["thinkingLevel"], "XHIGH")
                calls.append((json.get("continuationToken"), cfg["maxOutputTokens"]))
                return reply(reason, "{", "next") if len(calls) == 1 else reply("STOP", "}")

            with patch.object(neon.requests, "post", side_effect=send):
                self.assertEqual(neon.generate([], 60), "{}")
                self.assertEqual(calls, [(None, 96000), ("next", 131072 if reason == "MAX_TOKENS" else 96000)])

    def test_incomplete_or_wrong_model_fails(self):
        for result in [reply("MAX_TOKENS", "{"), reply("SAFETY", ""),
                       reply("STOP", "{}", model="unexpected"), Mock(status_code=402)]:
            with patch.object(neon.requests, "post", return_value=result) as post:
                with self.assertRaises(RuntimeError):
                    neon.generate([], 60)
                self.assertEqual(post.call_count, 1)

    def test_repeated_token_stops(self):
        with patch.object(neon.requests, "post", return_value=reply("CONTINUATION", "", "same")) as post:
            with self.assertRaises(RuntimeError):
                neon.generate([], 60)
            self.assertEqual(post.call_count, 2)


if __name__ == "__main__":
    unittest.main()
