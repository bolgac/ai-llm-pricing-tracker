#!/usr/bin/env bash
set -euo pipefail

URL="https://raw.githubusercontent.com/bolgac/ai-llm-pricing-tracker/main/data/models.json"

# All models, pretty printed
curl -fsSL "$URL" | jq .

# Only OpenAI models as a compact table
curl -fsSL "$URL" \
  | jq -r '.models[] | select(.provider=="openai")
           | "\(.id)\tin=\(.input_price_per_1m)\tout=\(.output_price_per_1m)"'

# Cheapest input across all providers
curl -fsSL "$URL" \
  | jq -r '.models | sort_by(.input_price_per_1m) | .[0].id'