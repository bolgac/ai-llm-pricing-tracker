import io
import json
import unittest
from unittest.mock import patch

from src.llm_pricing_tracker.collectors.openrouter import OpenRouterCollector


class _FakeHTTPResponse:
    def __init__(self, payload: dict) -> None:
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._raw

    def __enter__(self):
        return io.BytesIO(self._raw)

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


class TestOpenRouterCollector(unittest.TestCase):
    def test_provider_aliases(self):
        collector = OpenRouterCollector(
            user_agent="t",
            timeout=1,
            providers=["openai", "mistral", "xai"],
        )
        self.assertEqual(collector._match_provider("openai/gpt-4o"), "openai")
        self.assertEqual(
            collector._match_provider("mistralai/mistral-large"), "mistral"
        )
        self.assertEqual(collector._match_provider("x-ai/grok-2"), "xai")
        self.assertIsNone(collector._match_provider("anthropic/claude-3"))

    def test_collect_normalizes_and_filters_providers(self):
        fake_payload = {
            "data": [
                {
                    "id": "openai/gpt-4o-mini",
                    "context_length": 128000,
                    "top_provider": {"max_completion_tokens": 16384},
                    "pricing": {
                        "prompt": "0.00000015",
                        "completion": "0.0000006",
                        "input_cache_read": "0.000000075",
                    },
                },
                {
                    "id": "cohere/command-r-plus",
                    "context_length": 128000,
                    "pricing": {"prompt": "0.000003", "completion": "0.000015"},
                },
            ]
        }
        collector = OpenRouterCollector(
            user_agent="test",
            timeout=1,
            providers=["openai"],
        )
        with patch("urllib.request.urlopen", return_value=_FakeHTTPResponse(fake_payload)):
            items = collector.collect()

        self.assertEqual(len(items), 1)
        model = items[0]
        self.assertEqual(model.id, "openai/gpt-4o-mini")
        self.assertEqual(model.provider, "openai")
        self.assertEqual(model.model, "gpt-4o-mini")
        self.assertEqual(model.context_window, 128000)
        self.assertEqual(model.max_output_tokens, 16384)
        self.assertEqual(model.input_price_per_1m, 0.15)
        self.assertEqual(model.output_price_per_1m, 0.6)
        self.assertEqual(model.cached_input_price_per_1m, 0.075)
        self.assertEqual(model.currency, "USD")
        self.assertTrue(model.updated_at.endswith("Z"))


if __name__ == "__main__":
    unittest.main()