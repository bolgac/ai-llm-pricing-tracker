# src/pricing_tracker_server/collectors/google.py
from .html_table import HtmlTableCollector


class GoogleCollector(HtmlTableCollector):
    provider = "google"
    pricing_url = "https://ai.google.dev/pricing"