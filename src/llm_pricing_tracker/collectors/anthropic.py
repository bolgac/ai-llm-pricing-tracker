# src/pricing_tracker_server/collectors/anthropic.py
from .html_table import HtmlTableCollector


class AnthropicCollector(HtmlTableCollector):
    provider = "anthropic"
    pricing_url = "https://www.anthropic.com/pricing"