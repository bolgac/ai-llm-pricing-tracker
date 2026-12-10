from __future__ import annotations

from typing import Iterable

from .openrouter import OpenRouterCollector

DEFAULT_PROVIDERS: tuple[str, ...] = (
    "openai",
    "anthropic",
    "google",
    "mistral",
    "deepseek",
    "xai",
)


def build_openrouter_collector(
    providers: Iterable[str], user_agent: str, timeout: int
) -> OpenRouterCollector:
    return OpenRouterCollector(user_agent, timeout, providers=list(providers))