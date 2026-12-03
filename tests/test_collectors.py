import unittest

from src.llm_pricing_tracker.collectors.html_table import HtmlTableCollector
from src.llm_pricing_tracker.collectors.openrouter import OpenRouterCollector


class _FakeOpenAI(HtmlTableCollector):
    provider = "openai"
    pricing_url = "unused"

    def fetch_page(self):
        return """
        <table>
          <tr><td>GPT-4o mini</td><td>$0.15 / 1M input</td><td>$0.60 / 1M output</td></tr>
          <tr><td>Unparsed row</td><td>n/a</td></tr>
        </table>
        """


class TestHtmlParser(unittest.TestCase):
    def test_parses_named_rows(self):
        items = _FakeOpenAI(user_agent="test", timeout=1).collect()
        self.assertEqual(len(items), 1)
        m = items[0]
        self.assertEqual(m.provider, "openai")
        self.assertEqual(m.model, "gpt-4o")
        self.assertEqual(m.input_price_per_1m, 0.15)
        self.assertEqual(m.output_price_per_1m, 0.60)
        self.assertTrue(m.updated_at.endswith("Z"))


class TestOpenRouterMatching(unittest.TestCase):
    def test_provider_aliases(self):
        c = OpenRouterCollector(
            user_agent="t", timeout=1,
            providers=["openai", "mistral", "xai"],
        )
        self.assertEqual(c._match_provider("openai/gpt-4o"), "openai")
        self.assertEqual(c._match_provider("mistralai/mistral-large"), "mistral")
        self.assertEqual(c._match_provider("x-ai/grok-2"), "xai")
        self.assertIsNone(c._match_provider("anthropic/claude-3"))


if __name__ == "__main__":
    unittest.main()