# src/pricing_tracker_server/collectors/mistral.py
from .html_table import HtmlTableCollector


class MistralCollector(HtmlTableCollector):
    provider = "mistral"
    pricing_url = "https://mistral.ai/technology/#pricing"