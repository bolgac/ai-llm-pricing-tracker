from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Iterable

from .models import ModelPricing, utc_now_iso
from .validator import validate_payload

_FIELDS = [
    "id", "provider", "model", "context_window", "max_output_tokens",
    "input_price_per_1m", "output_price_per_1m",
    "cached_input_price_per_1m", "currency", "updated_at",
]


def build_payload(models: Iterable[ModelPricing]) -> dict:
    ordered = sorted(models, key=lambda m: m.id)
    return {
        "updated_at": utc_now_iso(),
        "count": len(ordered),
        "models": [m.to_dict() for m in ordered],
    }


def export(models: Iterable[ModelPricing], output_dir: str | Path) -> dict:
    payload = build_payload(models)
    errors = validate_payload(payload)
    if errors:
        raise ValueError("refusing to export invalid payload: " + "; ".join(errors))

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    (out / "models.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )
    (out / "models.min.json").write_text(
        json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8"
    )
    with (out / "models.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=_FIELDS)
        writer.writeheader()
        for m in payload["models"]:
            writer.writerow(m)
    return payload