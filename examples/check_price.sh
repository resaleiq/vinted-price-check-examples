#!/usr/bin/env bash
# Price check before you buy, from the shell. Free Resale IQ MCP server, no key.
# Usage: bash examples/check_price.sh "Adidas Samba" 35
set -euo pipefail
QUERY="${1:-Adidas Samba}"
PRICE="${2:-35}"
curl -s -X POST https://resaleiq.dev/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d "$(printf '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"check_vinted_item","arguments":{"query":"%s","price_eur":%s}}}' "$QUERY" "$PRICE")" \
| python3 -c 'import json,sys; print(json.load(sys.stdin)["result"]["content"][0]["text"])'
