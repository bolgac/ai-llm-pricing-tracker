from __future__ import annotations

import urllib.request
from abc import ABC, abstractmethod
from typing import Optional

from ..models import ModelPricing


class BaseCollector(ABC):
    provider: str = ""
    pricing_url: str = ""

    def __init__(self, user_agent: str, timeout: int = 30) -> None:
        self.user_agent = user_agent
        self.timeout = timeout

    def fetch_page(self) -> Optional[str]:
        req = urllib.request.Request(
            self.pricing_url,
            headers={
                "User-Agent": self.user_agent,
                "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except Exception:
            return None

    @abstractmethod
    def collect(self) -> list[ModelPricing]:
        ...