# src/pricing_tracker_server/collectors/deepseek.py
from .html_table import HtmlTableCollector


class DeepSeekCollector(HtmlTableCollector):
    provider = "deepseek"
    pricing_url = "https://platform.deepseek.com/api-docs/pricing/"