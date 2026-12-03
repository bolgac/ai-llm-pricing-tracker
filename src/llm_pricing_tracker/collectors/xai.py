# src/pricing_tracker_server/collectors/xai.py
from .html_table import HtmlTableCollector


class XAICollector(HtmlTableCollector):
    provider = "xai"
    pricing_url = "https://x.ai/api"