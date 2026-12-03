from __future__ import annotations

import json
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_URL = (
    "https://raw.githubusercontent.com/bolgac/"
    "ai-llm-pricing-tracker/main/data/models.json"
)


def fetch(url: str = DEFAULT_URL, timeout: int = 30) -> dict[str, Any]:
    req = urllib.request.Request(
        url, headers={"User-Agent": "llm-pricing-tracker-cli/0.1"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_local(path: str | Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def default_local_path() -> Path:
    """Resolve data/models.json relative to the installed package or CWD."""
    here = Path(__file__).resolve()
    for candidate in (
        here.parents[2] / "data" / "models.json",
        Path.cwd() / "data" / "models.json",
    ):
        if candidate.exists():
            return candidate
    return Path("data/models.json")