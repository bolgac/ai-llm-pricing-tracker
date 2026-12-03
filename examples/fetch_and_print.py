"""Local-first example: read models.json from disk and print a table."""

import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "models.json"


def main() -> None:
    payload = json.loads(DATA.read_text(encoding="utf-8"))
    print(f"updated_at={payload['updated_at']} count={payload['count']}")
    for m in payload["models"]:
        print(
            f"{m['id']:42s} "
            f"in=${m['input_price_per_1m']:.4f}/1M "
            f"out=${m['output_price_per_1m']:.4f}/1M"
        )


if __name__ == "__main__":
    main()