# Vinted price check API + MCP server (asking prices, 5 EU markets, listings left the shelf)

You found a listing. Before you pay, two questions: what is this item listed for on Vinted, and what is the most you can pay and still make a margin when you resell it?

These examples answer both from code. They call the [Resale IQ](https://resaleiq.dev/?utm_source=github&utm_medium=referral&utm_campaign=swarm_202612&utm_content=gh_vpce_home_01) MCP server at `https://resaleiq.dev/mcp`: free, read-only, **no key, no account, no Vinted login**. Copy them into your sourcing script, deal alert or Discord helper.

| Example | Language | What it does |
|---|---|---|
| [`examples/check_price.sh`](examples/check_price.sh) | curl + bash | Price check one item at a given price |
| [`examples/check_price.py`](examples/check_price.py) | Python 3.8+, stdlib only | Asking range, most to pay, verdict for one market |
| [`examples/fees.mjs`](examples/fees.mjs) | Node 18+ | Fees and profit on Vinted, then where you keep the most |

Each one was run once on 5 Dec 2026; the real output is in [`output/`](output/) and below.

## 1. curl: is EUR 35 a fair price for Adidas Samba?

```bash
bash examples/check_price.sh "Adidas Samba" 35
```

The raw call:

```bash
curl -s -X POST https://resaleiq.dev/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"check_vinted_item","arguments":{"query":"Adidas Samba","price_eur":35}}}'
```

Output (5 Dec 2026, data as of 4 Dec):

```text
Price check: EUR 35 is within the typical asking range.
Adidas Samba: BUY for resellers on Vinted (a sourcing verdict on resale margin, not a check that a given listing is genuine).
Typical asking price: EUR 30 to EUR 38 (from 3,649 comparable listings).
Pay at most EUR 21 when sourcing it.
1,164 listings left the shelf in the last 7 days (watched departures: a sale, a delisting or a reservation).
Confidence: MEDIUM. Observed prices are widely spread — treat the average as a range, not a point.
Prices are Vinted asking prices in Spain, France, Germany, Italy and Portugal, not confirmed sale prices.
```

The reply also carries `structuredContent` with the same figures as JSON fields (`typical_asking_low_eur`, `typical_asking_high_eur`, `max_buy_eur`, `departures_7d`, `verdict`, `price_check.position`), so your code never has to parse text.

## 2. Python: one market only (Vinted France)

```bash
python3 examples/check_price.py "Stone Island hoodie" 60 fr
```

```text
Stone Island Hoodie (fr)
  asking range:   EUR 55 to 70 (1083 listings)
  most to pay:    EUR 39 (to resell)
  verdict:        BUY  confidence MEDIUM
  your price:     EUR 60 -> in_range
  left the shelf: 191 listings in 7 days (sale, delisting or reservation)
  basis:          asking prices, not sale prices, data as of 2026-12-04
```

`market` takes `es`, `fr`, `de`, `it` or `pt`; leave it out for the five combined. Pass a Vinted item URL as the query and it reads the item from the URL.

## 3. JavaScript: what a EUR 40 resale leaves you

```bash
node examples/fees.mjs 40 12   # sale price 40, you paid 12
```

```text
--- Vinted EU ---
Vinted EU: a 40,00 € sale.
- No selling fee for the seller.
Total fees: 0,00 €. Payout: 40,00 €.
Profit after item cost (12,00 €) and shipping you pay (0,00 €): 28,00 € (70% of the sale price).
Break-even sale price: 12,00 €.
Vinted charges the buyer, not the seller: the buyer pays 0,70 € + 5% of the item price on top, plus shipping.
...

--- Where you keep the most ---
What a seller keeps from a 40,00 € sale, by platform (EUR, buyer pays shipping to the carrier, default category, no promoted listing):
1. eBay DE: fees 0,00 €, payout 40,00 €, profit 28,00 € (fees read 2026-10-04)
2. eBay FR: fees 0,00 €, payout 40,00 €, profit 28,00 € (fees read 2026-10-22)
3. eBay IT: fees 0,00 €, payout 40,00 €, profit 28,00 € (fees read 2026-10-22)
4. Kleinanzeigen: fees 0,00 €, payout 40,00 €, profit 28,00 € (fees read 2026-11-23)
5. Vinted EU: fees 0,00 €, payout 40,00 €, profit 28,00 € (fees read 2026-10-21)
6. Depop EU: fees 4,00 €, payout 36,00 €, profit 24,00 € (fees read 2026-10-04)
```

Full output: [`output/fees.mjs.txt`](output/fees.mjs.txt).

## What the numbers are (and are not)

- **Asking prices, not sale prices.** Every price comes from public Vinted listings in Spain, France, Germany, Italy and Portugal. Vinted does not publish what an item sold for, and neither do we.
- **"Left the shelf" is not "sold".** A departure is a watched listing that disappeared: a sale, a delisting or a reservation. We count them; we never call them sales.
- **Most to pay** is the asking range scaled down so a resale still leaves a margin (Vinted charges private sellers no selling fee; the buyer pays the platform fee). It is a sourcing ceiling, not an appraisal, and it does not tell you whether a listing is genuine. A price far below the range is a warning sign, not a bargain.
- **Thin data says so.** Every answer carries a confidence level and the number of comparable listings. A brand we do not track gets a plain "not tracked", never a guessed number.
- Fee figures carry the date they were read and the platform's own help page as source.

Not affiliated with Vinted. These examples read Resale IQ figures only; they never log in to Vinted, touch a Vinted account or load Vinted pages.

## Add it to Claude, ChatGPT, Cursor or any MCP client

Server URL: `https://resaleiq.dev/mcp` (Streamable HTTP, JSON replies, no sign-in).

Claude Code:

```bash
claude mcp add --transport http resaleiq https://resaleiq.dev/mcp
```

Cursor, Windsurf and other clients that read an `mcpServers` file:

```json
{
  "mcpServers": {
    "resaleiq": { "url": "https://resaleiq.dev/mcp" }
  }
}
```

Clients that only speak stdio (older Claude Desktop builds):

```json
{
  "mcpServers": {
    "resaleiq": { "command": "npx", "args": ["-y", "mcp-remote", "https://resaleiq.dev/mcp"] }
  }
}
```

In Claude or ChatGPT on the web, add the same URL as a custom connector.

The 7 tools (`tools/list`, read 5 Dec 2026):

| Tool | Answers |
|---|---|
| `check_vinted_item` | Asking range, most to pay, BUY / WATCH / SKIP for an item or a Vinted URL; optional price check |
| `calculate_resale_fees` | Fees, payout, profit and break-even on one marketplace (eBay, Vinted, Depop, Poshmark, Mercari, Etsy, Grailed, Vestiaire Collective, Whatnot, Kleinanzeigen) |
| `compare_resale_platforms` | Where a seller keeps the most from one sale |
| `calculate_max_buy_price` | The most to pay for an item you plan to resell |
| `calculate_lot_profit` | Profit and break-even of a job lot or bale |
| `compare_shipping_costs` | Carrier prices for a parcel on one route |
| `what_sells_on_vinted` | Items ranked by listings that left the shelf |

The free server gives a limited number of checks a day per connection.

## Need more: the REST API (Pro)

For a full feed (top models by 7-day departures, buy-below prices, observed sell-through, best sizes, brand rankings, deals, a watchlist and a portfolio P&L across the 76 brands tracked), use the REST API with an `X-Api-Key` header:

```bash
curl https://resaleiq.dev/api/model-signals?limit=20 -H "X-Api-Key: YOUR_KEY"
```

- Docs: [resaleiq.dev/api-docs](https://resaleiq.dev/api-docs?utm_source=github&utm_medium=referral&utm_campaign=swarm_202612&utm_content=gh_vpce_apidocs_01)
- OpenAPI 3.1 spec: [resaleiq.dev/openapi.json](https://resaleiq.dev/openapi.json)
- 60 requests per minute per key; errors are JSON with a `detail` field.
- Included with Resale IQ Pro, EUR 49 a month or EUR 490 a year: [resaleiq.dev/pricing](https://resaleiq.dev/pricing?utm_source=github&utm_medium=referral&utm_campaign=swarm_202612&utm_content=gh_vpce_pricing_01). Generate the key on your account page.

Beyond code, Resale IQ is a toolkit for resellers on Vinted, eBay, Depop, Poshmark, Mercari and Whatnot: [price checker](https://resaleiq.dev/tools/vinted-price-checker?utm_source=github&utm_medium=referral&utm_campaign=swarm_202612&utm_content=gh_vpce_checker_01), fee and profit calculators, listing tools and open data ([resaleiq-open-data](https://github.com/resaleiq/resaleiq-open-data), [secondhand-price-index](https://github.com/resaleiq/secondhand-price-index), CC BY 4.0).

## License

Code: MIT. Figures returned by the server: cite "Resale IQ (resaleiq.dev)" with the `data_as_of` date.

---
Explanation written with AI from the official source cited on this page.
