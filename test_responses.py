"""Regression tests for forwarding Cursor requests to a Responses endpoint."""

import unittest

from src.byok.responses_compat import (
    looks_like_responses_payload,
    sanitize_responses_payload,
)


class ResponsesCompatibilityTests(unittest.TestCase):
    def test_strip_only_top_level_unsupported_fields(self):
        for streaming in (True, False):
            with self.subTest(streaming=streaming):
                message = {"role": "user", "content": "hello"}
                request = {
                    "model": "example",
                    "input": [message],
                    "user": "cursor",
                    "metadata": {"source": "editor"},
                    "stream_options": {"include_usage": True},
                    "stream": streaming,
                }
                self.assertTrue(looks_like_responses_payload(request))
                self.assertEqual(
                    sanitize_responses_payload(request),
                    {"model": "example", "input": [message], "stream": streaming},
                )
                self.assertEqual(request["user"], "cursor")
                self.assertEqual(message["role"], "user")

    def test_chat_request_stays_on_chat_path(self):
        self.assertFalse(looks_like_responses_payload({
            "messages": [{"role": "user", "content": "hello"}],
            "user": "cursor",
        }))

    def test_absent_fields_do_not_change_payload(self):
        payload = {"input": "hello", "tools": []}
        self.assertEqual(sanitize_responses_payload(payload), payload)
