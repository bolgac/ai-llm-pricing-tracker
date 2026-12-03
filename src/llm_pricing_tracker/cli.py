from __future__ import annotations

import argparse
import json
import sys

from .fetcher import default_local_path, fetch, fetch_local
from .validator import validate_payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="llm-pricing",
        description="Query the AI LLM pricing dataset (local-first, remote optional).",
    )
    parser.add_argument("--url", default=None, help="Override remote URL")
    parser.add_argument("--local", default=None, help="Read a local models.json")
    parser.add_argument("--filter-provider", default=None)
    parser.add_argument("--filter-model", default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    try:
        if args.local:
            payload = fetch_local(args.local)
        elif args.url:
            payload = fetch(args.url)
        else:
            payload = fetch_local(default_local_path())
    except Exception as exc:
        print(f"load failed: {exc}", file=sys.stderr)
        return 2

    errors = validate_payload(payload)
    if errors:
        print("schema validation failed:", file=sys.stderr)
        for e in errors:
            print(" -", e, file=sys.stderr)
        return 1

    models = payload["models"]
    if args.filter_provider:
        models = [m for m in models if m["provider"] == args.filter_provider]
    if args.filter_model:
        needle = args.filter_model.lower()
        models = [m for m in models if needle in m["model"].lower()]

    if args.json:
        print(json.dumps(models, indent=2))
    else:
        for m in models:
            ctx = m["context_window"] if m["context_window"] is not None else "-"
            print(
                f"{m['id']:42s} in=${m['input_price_per_1m']:.4f}/1M  "
                f"out=${m['output_price_per_1m']:.4f}/1M  ctx={ctx}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())