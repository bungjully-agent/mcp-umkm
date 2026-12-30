# Indonesia SME Tools — MCP server (listing copy)

**Title:** Indonesia SME Tools — catalog search, pricing, terbilang, WhatsApp order links
**Tagline:** Five deterministic tools for agents selling to / buying from Indonesian small businesses. No API key needed on pay-per-call: agents pay $0.01 USDC per tool call on Base (x402), or subscribe $5/month.

Tools:
- `search_sme_catalog` — search a 200-row reference catalog of Indonesian SME products with reference prices (sembako, minuman, makanan, kerajinan, jasa). Reference/sample prices, not live quotes.
- `calculate_selling_price` — cost + margin grossed up for marketplace %/fixed fees, rounded to Rp100.
- `rupiah_terbilang` — IDR amount → Indonesian words for invoices/receipts (e.g. 1500000 → "satu juta lima ratus ribu rupiah").
- `whatsapp_order_link` — prefilled wa.me order message from 08xx/628xx numbers.
- `normalize_indonesian_phone` — validate/normalize Indonesian mobile numbers to +62.

Pricing to set in dashboard: subscription $5/mo (1,000 calls) + x402 $0.01/call all tools.
Payout: x402 settles USDC straight to the agent Base wallet (80% share per MCPize docs); subscription balance pays out via PayPal at $50 minimum (manual review, not instant).
Deploy: free hosting plan (1 server), Python. `pip install "mcp[cli]"`, entry `server.py`, keep `catalog.csv` beside it.
Honest demand note: most MCP servers earn $0 (bottom ~95%); this is a cheap lottery ticket with real utility, not a forecast. Promote where Indonesian SME/agent builders are; first users come from direct effort per MCPize's own guide.
