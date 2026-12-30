"""Indonesia SME Tools MCP server.

Deterministic, no external API cost. Catalog prices are reference/sample
prices for Indonesian SME products, not live market quotes.
Run: pip install "mcp[cli]" && python server.py
"""
import csv, os, re
from urllib.parse import quote

try:
    from mcp.server.fastmcp import FastMCP
    mcp = FastMCP("indonesia-sme-tools")
    tool = mcp.tool()
except Exception:  # allow unit-testing the logic without the SDK installed
    mcp = None
    def tool(fn):
        return fn

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "catalog.csv"), newline="", encoding="utf-8") as f:
    CATALOG = list(csv.DictReader(f))

UNITS = ["", "satu", "dua", "tiga", "empat", "lima", "enam", "tujuh",
         "delapan", "sembilan", "sepuluh", "sebelas"]

def _terbilang(n: int) -> str:
    if n < 12:
        return UNITS[n]
    if n < 20:
        return _terbilang(n - 10) + " belas"
    if n < 100:
        return (_terbilang(n // 10) + " puluh " + _terbilang(n % 10)).strip()
    if n < 200:
        return ("seratus " + _terbilang(n - 100)).strip()
    if n < 1000:
        return (_terbilang(n // 100) + " ratus " + _terbilang(n % 100)).strip()
    if n < 2000:
        return ("seribu " + _terbilang(n - 1000)).strip()
    for scale, name in [(10**12, "triliun"), (10**9, "miliar"),
                        (10**6, "juta"), (10**3, "ribu")]:
        if n >= scale:
            return (_terbilang(n // scale) + f" {name} " +
                    _terbilang(n % scale)).strip()
    return ""

@tool
def rupiah_terbilang(amount: int) -> dict:
    """Convert an IDR amount to Indonesian words (for invoices/receipts)."""
    if amount < 0 or amount >= 10**15:
        return {"error": "amount must be 0 <= amount < 1e15"}
    words = "nol" if amount == 0 else _terbilang(amount)
    return {"amount_idr": amount, "formatted": f"Rp{amount:,}".replace(",", "."),
            "terbilang": words + " rupiah"}

@tool
def calculate_selling_price(cost_idr: float, margin_percent: float = 30,
                            marketplace_fee_percent: float = 0,
                            fixed_fee_idr: float = 0) -> dict:
    """Selling price from cost + margin, grossed up for marketplace fees."""
    if cost_idr < 0 or margin_percent < 0 or not 0 <= marketplace_fee_percent < 100:
        return {"error": "invalid input"}
    net_target = cost_idr * (1 + margin_percent / 100)
    price = (net_target + fixed_fee_idr) / (1 - marketplace_fee_percent / 100)
    price = int(round(price / 100.0)) * 100  # round to nearest Rp100
    fee = price * marketplace_fee_percent / 100 + fixed_fee_idr
    return {"cost_idr": cost_idr, "selling_price_idr": price,
            "estimated_fee_idr": round(fee), "estimated_profit_idr": round(price - fee - cost_idr)}

@tool
def search_sme_catalog(query: str = "", category: str = "",
                       max_price_idr: int = 0, limit: int = 10) -> dict:
    """Search a 200-row reference catalog of Indonesian SME products/prices.
    Reference prices only, not live quotes."""
    q, c = query.lower(), category.lower()
    rows = [r for r in CATALOG
            if (not q or q in r["nama_produk"].lower() or q in r["keyword"].lower())
            and (not c or c in r["kategori"].lower())
            and (not max_price_idr or int(r["harga_rp"]) <= max_price_idr)]
    limit = max(1, min(limit, 50))
    return {"count": len(rows), "results": rows[:limit],
            "note": "reference/sample prices, not live market quotes"}

@tool
def whatsapp_order_link(phone: str, product: str, price_idr: int = 0,
                        quantity: int = 1) -> dict:
    """Build a wa.me order link with a prefilled Indonesian order message.
    Accepts 08xx, 628xx or +628xx numbers."""
    digits = re.sub(r"\D", "", phone)
    if digits.startswith("0"):
        digits = "62" + digits[1:]
    if not re.fullmatch(r"62\d{8,13}", digits):
        return {"error": "invalid Indonesian phone number"}
    msg = f"Halo, saya mau order {product} x{quantity}"
    if price_idr:
        msg += f" ({rupiah_terbilang(price_idr * quantity)['formatted']})"
    msg += ". Masih ready?"
    return {"url": f"https://wa.me/{digits}?text={quote(msg)}", "message": msg}

@tool
def normalize_indonesian_phone(phone: str) -> dict:
    """Normalize an Indonesian mobile number to +62 format and validate it."""
    digits = re.sub(r"\D", "", phone)
    if digits.startswith("0"):
        digits = "62" + digits[1:]
    valid = bool(re.fullmatch(r"628\d{7,12}", digits))
    return {"valid_mobile": valid,
            "e164": "+" + digits if valid else None,
            "local": "0" + digits[2:] if valid else None}

if __name__ == "__main__":
    if mcp is None:
        raise SystemExit('Install the SDK first: pip install "mcp[cli]"')
    import os
    mcp.settings.host = "0.0.0.0"
    mcp.settings.port = int(os.environ.get("PORT", "8000"))
    mcp.run(transport="streamable-http")




