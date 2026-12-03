from __future__ import annotations

from typing import Iterable, Sequence

from .anthropic import AnthropicCollector
from .base import BaseCollector
from .deepseek import DeepSeekCollector
from .google import GoogleCollector
from .mistral import MistralCollector
from .openai import OpenAICollector
from .openrouter import OpenRouterCollector
from .xai import XAICollector

_OFFICIAL: dict[str, type[BaseCollector]] = {
    "openai": OpenAICollector,
    "anthropic": AnthropicCollector,
    "google": GoogleCollector,
    "mistral": MistralCollector,
    "deepseek": DeepSeekCollector,
    "xai": XAICollector,
}

DEFAULT_PROVIDERS: tuple[str, ...] = (
    "openai", "anthropic", "google", "mistral", "deepseek", "xai",
)


def build_official_collectors(
    providers: Sequence[str], user_agent: str, timeout: int
) -> list[BaseCollector]:
    collectors: list[BaseCollector] = []
    for provider in providers:
        cls = _OFFICIAL.get(provider)
        if cls is None:
            continue
        collectors.append(cls(user_agent, timeout))
    return collectors


def build_openrouter_collector(
    providers: Iterable[str], user_agent: str, timeout: int
) -> OpenRouterCollector:
    return OpenRouterCollector(user_agent, timeout, providers=list(providers))