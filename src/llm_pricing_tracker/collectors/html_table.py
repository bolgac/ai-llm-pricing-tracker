from __future__ import annotations

import re

from ..models import ModelPricing, utc_now_iso
from ..normalization import slugify
from .base import BaseCollector

_PRICE_RE = re.compile(r"\$\s*([0-9]+(?:\.[0-9]+)?)\s*(?:/|per)?\s*1M", re.IGNORECASE)
_MODEL_TOKEN_RE = re.compile(r"[A-Za-z][\w.\-]{1,60}")


class HtmlTableCollector(BaseCollector):
    """Best-effort HTML pricing-table parser.

    Returns [] when the page cannot be fetched or contains no priceable rows.
    The pipeline falls back to OpenRouter for any provider with zero results.
    """

    def collect(self) -> list[ModelPricing]:
        html = self.fetch_page()
        if not html:
            return []
        return self._parse(html)

    def _parse(self, html: str) -> list[ModelPricing]:
        rows = re.findall(
            r"<tr[^>]*>(.*?)</tr>", html, flags=re.IGNORECASE | re.DOTALL
        )
        now = utc_now_iso()
        results: list[ModelPricing] = []
        for row in rows:
            prices = _PRICE_RE.findall(row)
            if len(prices) < 2:
                continue
            text = re.sub(r"<[^>]+>", " ", row)
            text = re.sub(r"\s+", " ", text).strip()
            pre_price = text.split("$")[0].strip()
            if not pre_price:
                continue
            name_token = pre_price.split()[0]
            if not _MODEL_TOKEN_RE.fullmatch(name_token):
                continue
            try:
                input_1m = float(prices[0])
                output_1m = float(prices[1])
            except ValueError:
                continue
            model_slug = slugify(name_token)
            if not model_slug:
                continue
            results.append(
                ModelPricing(
                    id=f"{self.provider}/{model_slug}",
                    provider=self.provider,
                    model=model_slug,
                    context_window=None,
                    max_output_tokens=None,
                    input_price_per_1m=input_1m,
                    output_price_per_1m=output_1m,
                    cached_input_price_per_1m=None,
                    currency="USD",
                    updated_at=now,
                )
            )
        return results