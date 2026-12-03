"""Zero-dependency example: fetch the dataset and find the cheapest model."""

import json
import urllib.request

URL = (
    "https://raw.githubusercontent.com/bolgac/"
    "ai-llm-pricing-tracker/main/data/models.json"
)


def load_models():
    req = urllib.request.Request(URL, headers={"User-Agent": "example/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))["models"]


def cheapest(provider):
    candidates = [m for m in load_models() if m["provider"] == provider]
    return min(candidates, key=lambda m: m["input_price_per_1m"])


if __name__ == "__main__":
    m = cheapest("openai")
    print(f"cheapest openai input: {m['id']} @ ${m['input_price_per_1m']}/1M")