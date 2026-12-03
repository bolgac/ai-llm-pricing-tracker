"""Self-contained live scraper — hits provider sources / OpenRouter directly.

Usage:
    python -m llm_pricing_tracker.scrape                # print summary + JSON
    python -m llm_pricing_tracker.scrape --json         # only JSON on stdout
    python -m llm_pricing_tracker.scrape --output-dir data
    python -m llm_pricing_tracker.scrape --providers openai,anthropic
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

from .collectors import (
    DEFAULT_PROVIDERS,
    build_official_collectors,
    build_openrouter_collector,
)
from .export import build_payload, export
from .models import ModelPricing

logger = logging.getLogger(__name__)


def collect(
    providers: list[str],
    user_agent: str,
    timeout: int,
) -> list[ModelPricing]:
    by_provider: dict[str, list[ModelPricing]] = {p: [] for p in providers}

    for collector in build_official_collectors(providers, user_agent, timeout):
        try:
            items = collector.collect()
        except Exception:
            logger.exception("official collector for %s raised", collector.provider)
            items = []
        if items:
            by_provider[collector.provider] = items
            logger.info("official %s: %d models", collector.provider, len(items))
        else:
            logger.warning("official %s returned no entries", collector.provider)

    missing = [p for p, items in by_provider.items() if not items]
    if missing:
        try:
            fallback = build_openrouter_collector(missing, user_agent, timeout).collect()
        except Exception:
            logger.exception("openrouter fallback raised")
            fallback = []
        for provider in missing:
            by_provider[provider] = [m for m in fallback if m.provider == provider]
            logger.info(
                "openrouter fallback %s: %d models",
                provider, len(by_provider[provider]),
            )

    merged: dict[str, ModelPricing] = {}
    for items in by_provider.values():
        for model in items:
            merged.setdefault(model.id, model)
    return list(merged.values())


def _resolve_providers(raw: str | None) -> list[str]:
    if not raw:
        return list(DEFAULT_PROVIDERS)
    return [p.strip() for p in raw.split(",") if p.strip()]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="llm-pricing-scrape",
        description=(
            "Fetch live LLM pricing directly from official provider pages, "
            "falling back to OpenRouter's public catalog."
        ),
    )
    parser.add_argument("--providers", default=None,
                        help="Comma-separated subset (default: all 6)")
    parser.add_argument("--output-dir", default=None,
                        help="If set, write models.json/.min.json/.csv here")
    parser.add_argument("--timeout", type=int, default=30)
    parser.add_argument("--user-agent", default="llm-pricing-tracker-scraper/0.1")
    parser.add_argument("--json", action="store_true",
                        help="Emit JSON to stdout (implies no --output-dir write to stdout)")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        stream=sys.stderr,
    )

    providers = _resolve_providers(args.providers)
    models = collect(providers, args.user_agent, args.timeout)
    if not models:
        print("scraper: no models collected", file=sys.stderr)
        return 1

    payload = build_payload(models)

    if args.output_dir:
        export(models, args.output_dir)
        logger.info("wrote datasets to %s", Path(args.output_dir).resolve())

    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(
            f"scraped {payload['count']} models "
            f"(updated_at={payload['updated_at']})"
        )
        for m in payload["models"]:
            ctx = m["context_window"] if m["context_window"] is not None else "-"
            print(
                f"{m['id']:42s} in=${m['input_price_per_1m']:.4f}/1M "
                f"out=${m['output_price_per_1m']:.4f}/1M ctx={ctx}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())