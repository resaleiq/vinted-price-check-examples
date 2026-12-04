#!/usr/bin/env python3
"""Price check before you buy: is this Vinted listing priced inside the usual asking range?

Calls the free, read-only Resale IQ MCP server (no key). Python 3.8+, standard library only.
Usage: python3 examples/check_price.py "Stone Island hoodie" 60 fr
"""
import json
import sys
import urllib.request

MCP_URL = "https://resaleiq.dev/mcp"


def call_tool(name, arguments):
    body = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": name, "arguments": arguments},
    }).encode()
    req = urllib.request.Request(
        MCP_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "vinted-price-check-examples/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)["result"]


def main():
    query = sys.argv[1] if len(sys.argv) > 1 else "Stone Island hoodie"
    price = float(sys.argv[2]) if len(sys.argv) > 2 else 60
    args = {"query": query, "price_eur": price}
    if len(sys.argv) > 3:
        args["market"] = sys.argv[3]  # es, fr, de, it or pt
    result = call_tool("check_vinted_item", args)
    data = result.get("structuredContent") or {}
    if data.get("result") != "verdict":
        print(result["content"][0]["text"])
        return
    check = data.get("price_check") or {}
    print(f"{data['product']} ({args.get('market', 'es+fr+de+it+pt')})")
    print(f"  asking range:   EUR {data['typical_asking_low_eur']} to {data['typical_asking_high_eur']}"
          f" ({data['comparable_listings']} listings)")
    print(f"  most to pay:    EUR {data['max_buy_eur']} (to resell)")
    print(f"  verdict:        {data['verdict']}  confidence {data['confidence']}")
    print(f"  your price:     EUR {check.get('price_eur')} -> {check.get('position')}")
    print(f"  left the shelf: {data['departures_7d']} listings in 7 days (sale, delisting or reservation)")
    print(f"  basis:          {data['price_basis']}, data as of {data['data_as_of']}")


if __name__ == "__main__":
    main()
