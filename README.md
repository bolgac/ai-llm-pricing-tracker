<h1 align="center">AI LLM Pricing Tracker</h1>

<p align="center">
  <strong>The single, always-fresh source of truth for LLM pricing.</strong><br/>
  Clean JSON / CSV datasets for OpenAI, Anthropic, Google Gemini, Mistral AI, DeepSeek, and xAI — refreshed automatically every day, plus a <em>self-contained</em> live scraper you can run yourself.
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
  <a href="#-standalone-live-scraper">Live Scraper</a> ·
  <a href="#-support--donations">Donate</a> ·
  <a href="#-contributing">Contributing</a>
</p>

---

## ✨ Why this project exists

Every LLM provider publishes pricing on a different page, in a different format,
and changes it whenever they feel like it. If you're building an app that routes
requests across models, you need **one canonical, machine-readable dataset** that
is actually current.

This project publishes exactly that — an automated, diff-tracked dataset that is:

- **Fresh**: re-verified on a recurring daily schedule.
- **Normalized**: every price is in **USD per 1M tokens**, so you can compare directly.
- **Deterministic**: only real price changes cause new commits — no noisy churn.
- **Self-servable**: the same logic is shipped as a **zero-dependency** CLI you can run yourself.

---

## 🔄 Live Data Guarantee

The datasets in this repository are updated automatically by a
**continuous verification pipeline** running on a private worker:

1. Every cycle, the worker scrapes official provider pricing pages.
2. If a provider page blocks or yields nothing, it falls back to
   [OpenRouter's public model catalog](https://openrouter.ai/api/v1/models).
3. New values are diffed against the last snapshot.
4. **Only if something actually changed** does the worker commit and push:

   > `chore(data): refresh LLM pricing snapshot`

That means every commit in `data/` corresponds to a real, verified pricing
change — you can watch the entire market move over time in `git log`.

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

URL = "https://raw.githubusercontent.com/bolgac/ai-llm-pricing-tracker/main/data/models.json"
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

## 🕸 Standalone Live Scraper

The public repo also ships a completely self-contained scraper — zero dependencies, hits official provider pages directly, falls back to OpenRouter when a page is dynamic, blocked, or empty. No hosted file is ever used.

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

1. For each of the 6 providers, try the official pricing page.
2. Any provider that returns no rows → retried against `https://openrouter.ai/api/v1/models`.
3. Per-provider failures are isolated — one bad source never sinks the run.
4. All output is validated against `schema/models.schema.json` before being written.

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

