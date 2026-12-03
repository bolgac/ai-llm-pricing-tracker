from __future__ import annotations

import re
from decimal import ROUND_HALF_UP, Decimal
from typing import Optional

_SLUG_RE = re.compile(r"[^a-z0-9]+")
_SIX_PLACES = Decimal("0.000001")
_MILLION = Decimal(1_000_000)


def slugify(value: str) -> str:
    return _SLUG_RE.sub("-", value.strip().lower()).strip("-")


def per_token_to_per_million(per_token: float | str | Decimal | None) -> Optional[float]:
    if per_token is None:
        return None
    scaled = (Decimal(str(per_token)) * _MILLION).quantize(
        _SIX_PLACES, rounding=ROUND_HALF_UP
    )
    return float(scaled)


def to_int_or_none(value: object) -> Optional[int]:
    if value is None:
        return None
    try:
        return int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None