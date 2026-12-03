import json
import tempfile
import unittest
from pathlib import Path

from src.llm_pricing_tracker.validator import validate_file, validate_payload


def _payload() -> dict:
    return {
        "updated_at": "2025-01-01T00:00:00Z",
        "count": 1,
        "models": [
            {
                "id": "openai/gpt-4o",
                "provider": "openai",
                "model": "gpt-4o",
                "context_window": 128000,
                "max_output_tokens": 16384,
                "input_price_per_1m": 2.5,
                "output_price_per_1m": 10.0,
                "cached_input_price_per_1m": 1.25,
                "currency": "USD",
                "updated_at": "2025-01-01T00:00:00Z",
            }
        ],
    }


class TestValidator(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate_payload(_payload()), [])

    def test_null_cached(self):
        p = _payload()
        p["models"][0]["cached_input_price_per_1m"] = None
        self.assertEqual(validate_payload(p), [])

    def test_bad_id(self):
        p = _payload()
        p["models"][0]["id"] = "openai/"
        self.assertTrue(validate_payload(p))

    def test_bad_provider(self):
        p = _payload()
        p["models"][0]["provider"] = "fake"
        self.assertTrue(validate_payload(p))

    def test_bad_timestamp(self):
        p = _payload()
        p["models"][0]["updated_at"] = "2025-01-01T00:00:00+00:00"
        self.assertTrue(validate_payload(p))

    def test_validate_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "models.json"
            path.write_text(json.dumps(_payload()))
            self.assertEqual(validate_file(path), [])


if __name__ == "__main__":
    unittest.main()