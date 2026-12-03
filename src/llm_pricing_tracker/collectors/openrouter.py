from __future__ import annotations

import json
import urllib.request
from typing import Iterable, Optional

from ..models import ModelPricing, utc_now_iso
from ..normalization import per_token_to_per_million, slugify, to_int_or_none
from .base import BaseCollector

OPENROUTER_URL = "https://openrouter.ai/api/v1/models"

_PROVIDER_PREFIXES: dict[str, tuple[str, ...]] = {
    "openai": ("openai/",),
    "anthropic": ("anthropic/",),
    "google": ("google/",),
    "mistral": ("mistralai/", "mistral/"),
    "deepseek": ("deepseek/",),
    "xai": ("x-ai/", "xai/"),
}


class OpenRouterCollector(BaseCollector):
    provider = "openrouter"
    pricing_url = OPENROUTER_URL

    def __init__(
        self,
        user_agent: str,
        timeout: int = 30,
        providers: Iterable[str] | None = None,
    ) -> None:
        super().__init__(user_agent, timeout)
        self.target_providers = (
            list(providers)
            if providers
            else ["openai", "anthropic", "google", "mistral", "deepseek", "xai"]
        )

    def fetch_page(self) -> Optional[str]:
        req = urllib.request.Request(
            self.pricing_url,
            headers={"User-Agent": self.user_agent, "Accept": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except Exception:
            return None

    def _match_provider(self, model_id: str) -> Optional[str]:
        lower = model_id.lower()
        for provider, prefixes in _PROVIDER_PREFIXES.items():
            if provider not in self.target_providers:
                continue
            if any(lower.startswith(p) for p in prefixes):
                return provider
        return None

    def collect(self) -> list[ModelPricing]:
        body = self.fetch_page()
        if not body:
            return []
        try:
            payload = json.loads(body)
        except json.JSONDecodeError:
            return []
        data = payload.get("data") or []
        now = utc_now_iso()
        results: list[ModelPricing] = []

        for entry in data:
            if not isinstance(entry, dict):
                continue
            model_id = entry.get("id", "")
            if not isinstance(model_id, str) or "/" not in model_id:
                continue
            provider = self._match_provider(model_id)
            if provider is None:
                continue
            pricing = entry.get("pricing") or {}
            input_per_token = pricing.get("prompt")
            output_per_token = pricing.get("completion")
            if input_per_token is None or output_per_token is None:
                continue
            input_1m = per_token_to_per_million(input_per_token)
            output_1m = per_token_to_per_million(output_per_token)
            if input_1m is None or output_1m is None:
                continue

            cached_1m = None
            cached_per_token = pricing.get("input_cache_read")
            if cached_per_token is not None:
                cached_1m = per_token_to_per_million(cached_per_token)

            top = entry.get("top_provider") or {}
            context = to_int_or_none(entry.get("context_length"))
            max_out = to_int_or_none(top.get("max_completion_tokens"))
            model_slug = slugify(model_id.split("/", 1)[1])
            if not model_slug:
                continue

            results.append(
                ModelPricing(
                    id=f"{provider}/{model_slug}",
                    provider=provider,
                    model=model_slug,
                    context_window=context,
                    max_output_tokens=max_out,
                    input_price_per_1m=input_1m,
                    output_price_per_1m=output_1m,
                    cached_input_price_per_1m=cached_1m,
                    currency="USD",
                    updated_at=now,
                )
            )
        return results