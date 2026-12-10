<h1 align="center">AI LLM Pricing Tracker</h1>

<p align="center">
  <strong>Normalized LLM pricing snapshots &amp; price-change history in one place.</strong><br/>
  Ready-to-use JSON / minified JSON / CSV datasets for OpenAI, Anthropic, Google Gemini, Mistral AI, DeepSeek, and xAI — synced from OpenRouter with diff tracking and a <em>zero-dependency</em> CLI.
</p>

<p align="center">
  <a href="https://github.com/bolgac/ai-llm-pricing-tracker/stargazers">
    <img alt="GitHub Stars" src="https://img.shields.io/github/stars/bolgac/ai-llm-pricing-tracker?style=for-the-badge&logo=github">
  </a>
  <a href="https://github.com/bolgac/ai-llm-pricing-tracker/commits/main">
    <img alt="Last Commit" src="https://img.shields.io/github/last-commit/bolgac/ai-llm-pricing-tracker?style=for-the-badge&logo=git">
  </a>
  <img alt="Automated Daily Sync" src="https://img.shields.io/badge/sync-daily%20automated-brightgreen?style=for-the-badge&logo=githubactions">
  <img alt="Zero Dependencies" src="https://img.shields.io/badge/dependencies-zero-blueviolet?style=for-the-badge&logo=python">
  <a href="./LICENSE">
    <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue?style=for-the-badge">
  </a>
</p>

<p align="center">
  <a href="#-datasets">Datasets</a> ·
  <a href="#-schema">Schema</a> ·
  <a href="#-quickstart">Quickstart</a> ·
  <a href="#-standalone-live-sync">Live Sync</a> ·
  <a href="#-support--donations">Donate</a> ·
  <a href="#-contributing">Contributing</a>
</p>

---

## ✨ Why this project exists

While OpenRouter exposes live model listings via its API, building routing tools,
cost calculators, or research benchmarks often requires **normalized per-1M pricing,
trackable price-change history, and ready-to-consume files** without writing custom
ingestion or diffing logic yourself.

This project provides exactly that — a clean, diff-tracked dataset built on top of
OpenRouter:

- **Change-tracked**: diffs each run against the prior snapshot so you can trace price changes over time.
- **Normalized**: every price is converted to **USD per 1M tokens** with consistent model slugs and fields.
- **Deterministic**: only real price changes produce new commits — no noisy churn.
- **Ready-to-use**: published as static `JSON`, `min.json`, and `CSV` files alongside a **zero-dependency** CLI.

---

## 🔄 Live Data Guarantee

The datasets in this repository are updated automatically by a
**continuous verification pipeline** running on a private worker:

1. Every cycle, the worker fetches normalized model pricing from
   [OpenRouter's public model catalog](https://openrouter.ai/api/v1/models) for the target providers.
2. New values are normalized, validated, and diffed against the last snapshot (recording price history on the server).
3. **Only if something actually changed** does the worker commit and push:

   > `chore(data): refresh LLM pricing snapshot`

That means every commit in `data/` corresponds to a real, verified pricing
change — you can inspect how model pricing evolves over time in `git log`.

**Cadence:** daily by default; configurable in the worker.

---

## 📦 Datasets

### Direct endpoints

| File | Format | Raw URL | Best for |
| --- | --- | --- | --- |
| `models.json` | Pretty JSON | [`raw.githubusercontent.com/bolgac/ai-llm-pricing-tracker/main/data/models.json`](https://raw.githubusercontent.com/bolgac/ai-llm-pricing-tracker/main/data/models.json) | Humans, diff-reviewing, small docs |
| `models.min.json` | Minified JSON | [`…/data/models.min.json`](https://raw.githubusercontent.com/bolgac/ai-llm-pricing-tracker/main/data/models.min.json) | Runtime clients, edge runtimes |
| `models.csv` | CSV | [`…/data/models.csv`](https://raw.githubusercontent.com/bolgac/ai-llm-pricing-tracker/main/data/models.csv) | Excel, pandas, BI tools |
| `models.schema.json` | JSON Schema (2020-12) | [`…/schema/models.schema.json`](https://raw.githubusercontent.com/bolgac/ai-llm-pricing-tracker/main/schema/models.schema.json) | Validation, codegen |

### Covered providers

| Provider | Slug |
| --- | --- |
| OpenAI | `openai` |
| Anthropic | `anthropic` |
| Google Gemini | `google` |
| Mistral AI | `mistral` |
| DeepSeek | `deepseek` |
| xAI (Grok) | `xai` |

---

## 📐 Schema

Top-level object:

| Field | Type | Nullable | Description | Example |
| --- | --- | --- | --- | --- |
| `updated_at` | `string` (ISO-8601 UTC, ends `Z`) | no | When this snapshot was produced | `"2025-03-14T07:12:55Z"` |
| `count` | `integer` | no | Number of entries in `models` | `128` |
| `models` | `array<Model>` | no | All normalized pricing rows | `[ ... ]` |

Each `Model`:

| Field | Type | Unit | Nullable | Description | Example |
| --- | --- | --- | --- | --- | --- |
| `id` | `string` | — | no | `"{provider}/{model}"`, lowercase, URL-safe | `"openai/gpt-4o"` |
| `provider` | `enum` | — | no | One of `openai`, `anthropic`, `google`, `mistral`, `deepseek`, `xai` | `"openai"` |
| `model` | `string` | — | no | Normalized slug of the model | `"gpt-4o"` |
| `context_window` | `integer` | tokens | yes | Max context window | `128000` |
| `max_output_tokens` | `integer` | tokens | yes | Max output per request | `16384` |
| `input_price_per_1m` | `number` | USD / 1M tokens | no | Prompt/input price | `2.5` |
| `output_price_per_1m` | `number` | USD / 1M tokens | no | Completion/output price | `10.0` |
| `cached_input_price_per_1m` | `number` | USD / 1M tokens | yes | Cached-input price | `1.25` |
| `currency` | `string` | — | no | Always `"USD"` | `"USD"` |
| `updated_at` | `string` | — | no | Per-row timestamp (ISO-8601 UTC, ends `Z`) | `"2025-03-14T07:12:55Z"` |

**Precision guarantee:** every per-1M conversion uses `Decimal` with
`ROUND_HALF_UP` at 6 decimal places — no float artifacts, no surprise pricing.

---

## 🚀 Quickstart

### Python (standard library only)

```python
import json, urllib.request

URL = "[https://raw.githubusercontent.com/bolgac/ai-llm-pricing-tracker/main/data/models.json](https://raw.githubusercontent.com/bolgac/ai-llm-pricing-tracker/main/data/models.json)"
with urllib.request.urlopen(URL, timeout=30) as resp:
    data = json.loads(resp.read())

for m in data["models"]:
    print(f"{m['id']:40s} in=${m['input_price_per_1m']}/1M out=${m['output_price_per_1m']}/1M")
```
### JavaScript / Node.js 18+ (fetch)

```js
const URL = "https://raw.githubusercontent.com/bolgac/ai-llm-pricing-tracker/main/data/models.json";
const { models, updated_at } = await (await fetch(URL)).json();
console.table(models.map(({ id, input_price_per_1m, output_price_per_1m }) => ({
  id, input: input_price_per_1m, output: output_price_per_1m,
})));
console.log("data updated at", updated_at);
```

### cURL + jq

```bash
curl -fsSL https://raw.githubusercontent.com/bolgac/ai-llm-pricing-tracker/main/data/models.json \
  | jq -r '.models[] | select(.provider=="openai") | "\(.id)\t\(.input_price_per_1m)\t\(.output_price_per_1m)"'
```

## 🕸 Standalone Live Sync

The public repo also ships a self-contained, zero-dependency sync script that fetches normalized pricing directly from OpenRouter and exports `JSON`, `min.json`, and `CSV` files.

```bash
git clone https://github.com/bolgac/ai-llm-pricing-tracker.git
cd ai-llm-pricing-tracker

# Print a fresh live snapshot to stdout
python -m llm_pricing_tracker.scrape

# Emit JSON only (pipeable)
python -m llm_pricing_tracker.scrape --json

# Restrict providers
python -m llm_pricing_tracker.scrape --providers openai,anthropic

# Write models.json / models.min.json / models.csv to a directory
python -m llm_pricing_tracker.scrape --output-dir data
```

### Behavior

1. Fetches and filters models for the selected providers from `https://openrouter.ai/api/v1/models`.
2. Normalizes per-token prices to USD per 1M tokens and standardizes model slugs and metadata.
3. Validates all output against `schema/models.schema.json` before writing files.

You can also install it as a CLI:

```bash
pip install -e .
llm-pricing-scrape --json | jq '.count'
```

And query published data locally or remotely:

```bash
llm-pricing --local data/models.json
llm-pricing --filter-provider openai
llm-pricing --url https://raw.githubusercontent.com/bolgac/ai-llm-pricing-tracker/main/data/models.json
```

## 💖 Support & Donations

This project is maintained by volunteers and funded entirely by community sponsorships. Donations cover server time, bandwidth, and new provider integrations.

- ⭐ **[GitHub Sponsors](https://github.com/sponsors/bolgac)** — recurring support
- ☕ **[Buy Me a Coffee](https://www.buymeacoffee.com/bolgac)**

### Crypto (multi-network)

| Network / Asset | Address |
| :--- | :--- |
| **BTC (Bitcoin)** | `3FiGD5moqSctBY93h11H3TvPncWLCe5up5` |
| **USDT / USDC — BEP20 (BSC)** | `0xac25c934e64a95ba38a5ca2c8ca149c8bf13eaa3` |
| **USDT / USDC — ERC20 (Ethereum)** | `0xac25c934e64a95ba38a5ca2c8ca149c8bf13eaa3` |
| **USDT — TRC20 (Tron)** | `T9zmkRHR49PKNgi2GvFReWzoX6mxvXwCwQ` |
| **SOL (Solana)** | `E5ap3b8C8hDi8rssmnoosMLer3nRefzaEJQYRW4LdkgE` |

> ⚠️ **Always double-check the network before sending.** Sending on the wrong network means the funds cannot be recovered. Placeholder addresses in this template must be replaced before use.

**Your support pays for:** provider API access quotas, server hosting, upstream scraping fixes, and time spent adding new providers.

*Every sponsor is listed in the changelog.*

## 🤝 Contributing

Found a pricing discrepancy or a provider we don't cover yet?

1. **[Open an Issue](https://github.com/bolgac/ai-llm-pricing-tracker/issues/new)** with a link to the provider's pricing page and the correct values.
2. **Or [open a PR](https://github.com/bolgac/ai-llm-pricing-tracker/pulls)** that modifies `data/models.json` and `data/models.csv` together — the automated validation pipeline will run both through the same schema check the worker uses.
3. For new providers, please first **[open an Issue](https://github.com/bolgac/ai-llm-pricing-tracker/issues/new)** so we can agree on the slug and the source-of-truth URL.

All contributors are expected to follow the **[Contributor Covenant](https://www.contributor-covenant.org/)**.

## 📄 License

**[MIT](LICENSE)** © bolgac.

Datasets are published under the same MIT license. Attribution is appreciated but not required.

---

