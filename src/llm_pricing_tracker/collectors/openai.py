# src/pricing_tracker_server/collectors/openai.py
from .html_table import HtmlTableCollector


class OpenAICollector(HtmlTableCollector):
    provider = "openai"
    pricing_url = "https://openai.com/api/pricing/"