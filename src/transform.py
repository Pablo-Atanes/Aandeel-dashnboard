"""Compute ratios, classify the company, and extract leadership."""

from __future__ import annotations

from typing import Any

from src.fetch import safe_get


def _pct(value: Any) -> str:
    if value in (None, "N/A"):
        return "N/A"
    try:
        return f"{float(value) * 100:.2f}%"
    except (TypeError, ValueError):
        return "N/A"


def _num(value: Any, digits: int = 2) -> str:
    if value in (None, "N/A"):
        return "N/A"
    try:
        return f"{float(value):.{digits}f}"
    except (TypeError, ValueError):
        return "N/A"


def _money(value: Any) -> str:
    if value in (None, "N/A"):
        return "N/A"
    try:
        v = float(value)
    except (TypeError, ValueError):
        return "N/A"
    for unit, factor in (("T", 1e12), ("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if abs(v) >= factor:
            return f"${v / factor:.2f}{unit}"
    return f"${v:.0f}"


def is_bank(info: dict) -> bool:
    sector = str(safe_get(info, "sector", "")).lower()
    industry = str(safe_get(info, "industry", "")).lower()
    return "financial" in sector and "bank" in industry


def compute_ratios(info: dict) -> dict:
    bank = is_bank(info)

    liquidity = {
        "Current ratio": "N/A" if bank else _num(safe_get(info, "currentRatio", None)),
        "Quick ratio": "N/A" if bank else _num(safe_get(info, "quickRatio", None)),
    }

    solvency = {
        "Debt / Equity": "N/A" if bank else _num(safe_get(info, "debtToEquity", None)),
        "Interest coverage": _num(safe_get(info, "interestCoverage", None)),
    }

    profitability = {
        "ROE": _pct(safe_get(info, "returnOnEquity", None)),
        "ROA": _pct(safe_get(info, "returnOnAssets", None)),
        "Net margin": _pct(safe_get(info, "profitMargins", None)),
        "Operating margin": _pct(safe_get(info, "operatingMargins", None)),
    }

    valuation = {
        "P/E (trailing)": _num(safe_get(info, "trailingPE", None)),
        "P/B": _num(safe_get(info, "priceToBook", None)),
        "EV / EBITDA": _num(safe_get(info, "enterpriseToEbitda", None)),
        "Dividend yield": _pct(safe_get(info, "dividendYield", None)),
        "EPS (trailing)": _num(safe_get(info, "trailingEps", None)),
    }

    return {
        "liquidity": liquidity,
        "solvency": solvency,
        "profitability": profitability,
        "valuation": valuation,
        "is_bank": bank,
    }


def extract_officers(officers: list[dict]) -> dict:
    def _find(keyword: str) -> dict | None:
        for o in officers or []:
            title = str(o.get("title", "")).lower()
            if keyword in title:
                return {
                    "name": o.get("name", "N/A"),
                    "title": o.get("title", "N/A"),
                    "age": o.get("age", "N/A"),
                }
        return None

    return {
        "ceo": _find("ceo") or _find("chief executive"),
        "cfo": _find("cfo") or _find("chief financial"),
    }


def build_key_facts(info: dict) -> dict:
    return {
        "sector": safe_get(info, "sector"),
        "industry": safe_get(info, "industry"),
        "market_cap": _money(safe_get(info, "marketCap", None)),
        "cik": safe_get(info, "cik"),
        "employees": (
            f"{int(safe_get(info, 'fullTimeEmployees', 0)):,}"
            if safe_get(info, "fullTimeEmployees", None) not in (None, "N/A")
            else "N/A"
        ),
    }


def format_peers(peer_rows: list[dict]) -> list[dict]:
    formatted = []
    for r in peer_rows:
        formatted.append({
            "ticker": r["ticker"],
            "name": r["name"],
            "market_cap": _money(r["market_cap"]),
            "pe": _num(r["pe"]),
            "pb": _num(r["pb"]),
            "roe": _pct(r["roe"]),
            "dividend_yield": _pct(r["dividend_yield"]),
        })
    return formatted


def format_news(news_items: list[dict]) -> list[dict]:
    from datetime import datetime, timezone
    formatted = []
    for n in news_items or []:
        content = n.get("content") or n
        title = content.get("title") or n.get("title") or "Untitled"
        publisher = (
            (content.get("provider") or {}).get("displayName")
            or n.get("publisher")
            or "N/A"
        )
        link = (
            (content.get("canonicalUrl") or {}).get("url")
            or content.get("clickThroughUrl", {}).get("url") if isinstance(content.get("clickThroughUrl"), dict) else None
        ) or n.get("link", "")
        ts = content.get("pubDate") or n.get("providerPublishTime")
        if isinstance(ts, (int, float)):
            date = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")
        elif isinstance(ts, str):
            date = ts[:10]
        else:
            date = "N/A"
        formatted.append({
            "title": title,
            "publisher": publisher,
            "date": date,
            "link": link,
        })
    return formatted


def revenue_series(financials) -> list[tuple[str, float]]:
    """Return [(year, revenue), ...] sorted oldest → newest, up to 4 years."""
    if financials is None or financials.empty:
        return []
    try:
        row = financials.loc["Total Revenue"]
    except KeyError:
        return []
    pairs = [(c.strftime("%Y") if hasattr(c, "strftime") else str(c)[:4], float(v))
             for c, v in row.items() if v is not None and v == v]  # NaN check
    pairs.sort(key=lambda x: x[0])
    return pairs[-4:]
