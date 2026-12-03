from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Optional


@dataclass
class ModelPricing:
    id: str
    provider: str
    model: str
    context_window: Optional[int]
    max_output_tokens: Optional[int]
    input_price_per_1m: float
    output_price_per_1m: float
    cached_input_price_per_1m: Optional[float]
    currency: str
    updated_at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")