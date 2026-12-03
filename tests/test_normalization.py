import unittest

from src.llm_pricing_tracker.normalization import (
    per_token_to_per_million,
    slugify,
    to_int_or_none,
)


class TestSlugify(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(slugify("GPT-4o Mini"), "gpt-4o-mini")

    def test_symbols(self):
        self.assertEqual(slugify("  Llama_3.1 405B!! "), "llama-3-1-405b")


class TestPerToken(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(per_token_to_per_million("0.0000025"), 2.5)

    def test_none(self):
        self.assertIsNone(per_token_to_per_million(None))

    def test_half_up(self):
        self.assertEqual(per_token_to_per_million("0.0000005"), 0.5)


class TestToInt(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(to_int_or_none("128000"), 128000)

    def test_invalid(self):
        self.assertIsNone(to_int_or_none("nope"))


if __name__ == "__main__":
    unittest.main()