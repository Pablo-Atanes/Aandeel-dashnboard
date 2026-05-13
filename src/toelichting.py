"""Auto-build the why/how narrative section from yfinance facts."""

from __future__ import annotations

from src.fetch import safe_get


def _first_sentences(text: str, n: int = 3) -> str:
    if not text or text == "N/A":
        return ""
    parts = [p.strip() for p in text.replace("\n", " ").split(". ") if p.strip()]
    if not parts:
        return ""
    snippet = ". ".join(parts[:n])
    return snippet if snippet.endswith(".") else snippet + "."


def _fmt_pct(v) -> str:
    try:
        return f"{float(v) * 100:.1f}%"
    except (TypeError, ValueError):
        return "an undisclosed amount"


def _fmt_emp(v) -> str:
    try:
        return f"{int(v):,}"
    except (TypeError, ValueError):
        return "an undisclosed number of"


def _fmt_money(v) -> str:
    try:
        v = float(v)
    except (TypeError, ValueError):
        return "an undisclosed market value"
    for unit, factor in (("trillion", 1e12), ("billion", 1e9), ("million", 1e6)):
        if abs(v) >= factor:
            return f"${v / factor:.1f} {unit}"
    return f"${v:.0f}"


def build_toelichting(info: dict, ratios: dict) -> str:
    name = safe_get(info, "longName", "The company")
    sector = safe_get(info, "sector", "diversified")
    industry = safe_get(info, "industry", "its industry")
    employees = _fmt_emp(safe_get(info, "fullTimeEmployees", None))
    market_cap = _fmt_money(safe_get(info, "marketCap", None))
    summary = _first_sentences(safe_get(info, "longBusinessSummary", ""), n=3)
    roe = ratios.get("profitability", {}).get("ROE", "N/A")
    revenue_growth = safe_get(info, "revenueGrowth", None)
    rev_growth_str = _fmt_pct(revenue_growth) if revenue_growth not in (None, "N/A") else "stable"

    intro = (
        f"{name} is a {sector} company operating in {industry}. "
        f"With {employees} employees and a market capitalisation of {market_cap}, "
        f"it sits among the larger players in its space."
    )

    how = (
        f" {summary}" if summary else
        " Detailed business activities were not disclosed in the available data."
    )

    why = (
        f" Recent financials indicate revenue growth of {rev_growth_str} "
        f"and a return on equity of {roe}, "
        f"which together signal how efficiently the business is converting capital into earnings."
    )

    return intro + how + why
