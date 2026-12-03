from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

_PROVIDERS = {"openai", "anthropic", "google", "mistral", "deepseek", "xai"}
_ID_RE = re.compile(r"^[a-z0-9-]+/[a-z0-9._-]+$")
_TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")

_REQUIRED_MODEL_KEYS = (
    "id", "provider", "model", "context_window", "max_output_tokens",
    "input_price_per_1m", "output_price_per_1m",
    "cached_input_price_per_1m", "currency", "updated_at",
)


def validate_payload(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for key in ("updated_at", "count", "models"):
        if key not in payload:
            errors.append(f"missing required key: {key}")
    if errors:
        return errors

    models = payload["models"]
    if not isinstance(models, list):
        return ["models must be a list"]
    if payload["count"] != len(models):
        errors.append(
            f"count ({payload['count']}) does not match models length ({len(models)})"
        )

    seen: set[str] = set()
    for i, m in enumerate(models):
        prefix = f"models[{i}]"
        if not isinstance(m, dict):
            errors.append(f"{prefix}: entry must be an object")
            continue
        for key in _REQUIRED_MODEL_KEYS:
            if key not in m:
                errors.append(f"{prefix}: missing {key}")
        if "id" not in m or "provider" not in m:
            continue
        if not isinstance(m["id"], str) or not _ID_RE.match(m["id"]):
            errors.append(f"{prefix}: invalid id {m['id']!r}")
        elif not m["id"].startswith(m["provider"] + "/"):
            errors.append(f"{prefix}: id must start with '{m['provider']}/'")
        if m["id"] in seen:
            errors.append(f"{prefix}: duplicate id {m['id']!r}")
        seen.add(m["id"])
        if m.get("provider") not in _PROVIDERS:
            errors.append(f"{prefix}: invalid provider {m.get('provider')!r}")
        for key in ("input_price_per_1m", "output_price_per_1m"):
            v = m.get(key)
            if not isinstance(v, (int, float)) or isinstance(v, bool) or v < 0:
                errors.append(f"{prefix}: {key} must be a non-negative number")
        ci = m.get("cached_input_price_per_1m")
        if ci is not None and (
            not isinstance(ci, (int, float)) or isinstance(ci, bool) or ci < 0
        ):
            errors.append(
                f"{prefix}: cached_input_price_per_1m must be null or non-negative"
            )
        for key in ("context_window", "max_output_tokens"):
            v = m.get(key)
            if v is not None and (not isinstance(v, int) or isinstance(v, bool)):
                errors.append(f"{prefix}: {key} must be int or null")
        if m.get("currency") != "USD":
            errors.append(f"{prefix}: currency must be USD")
        ts = m.get("updated_at", "")
        if not isinstance(ts, str) or not _TS_RE.match(ts):
            errors.append(f"{prefix}: updated_at must be ISO-8601 Z timestamp")
    return errors


def validate_file(path: str | Path) -> list[str]:
    return validate_payload(json.loads(Path(path).read_text(encoding="utf-8")))