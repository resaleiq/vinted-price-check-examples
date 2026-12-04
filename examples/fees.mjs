// What a resale really leaves after fees, then which platform leaves the most.
// Calls the free, read-only Resale IQ MCP server (no key). Node 18+ (built-in fetch).
// Usage: node examples/fees.mjs 40 12
const MCP_URL = "https://resaleiq.dev/mcp";

async function callTool(name, args) {
  const res = await fetch(MCP_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json, text/event-stream",
      "User-Agent": "vinted-price-check-examples/1.0",
    },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/call", params: { name, arguments: args } }),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return (await res.json()).result;
}

const salePrice = Number(process.argv[2] ?? 40);
const itemCost = Number(process.argv[3] ?? 12);

const vinted = await callTool("calculate_resale_fees", { platform: "vinted-eu", sale_price: salePrice, item_cost: itemCost });
console.log("--- Vinted EU ---");
console.log(vinted.content[0].text);

const compare = await callTool("compare_resale_platforms", { sale_price: salePrice, currency: "EUR", item_cost: itemCost });
console.log("\n--- Where you keep the most ---");
console.log(compare.content[0].text);
