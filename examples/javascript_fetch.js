// Node.js 18+ (uses global fetch)
const URL =
  "https://raw.githubusercontent.com/bolgac/ai-llm-pricing-tracker/main/data/models.json";

const res = await fetch(URL);
if (!res.ok) throw new Error(`HTTP ${res.status}`);
const { models, updated_at } = await res.json();

console.log(`updated_at=${updated_at} count=${models.length}`);
for (const m of models) {
  console.log(
    `${m.id.padEnd(42)} in=$${m.input_price_per_1m.toFixed(4)}/1M ` +
      `out=$${m.output_price_per_1m.toFixed(4)}/1M`
  );
}