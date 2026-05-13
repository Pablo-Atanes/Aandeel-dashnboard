"""End-to-end orchestrator. Run as: python build_report.py JPM"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

from config.peers import get_peers
from src.charts import price_chart, revenue_chart
from src.fetch import fetch_company, fetch_peers, safe_get
from src.pdf import html_to_pdf
from src.render import render_html
from src.toelichting import build_toelichting
from src.transform import (
    build_key_facts,
    compute_ratios,
    extract_officers,
    format_news,
    format_peers,
    revenue_series,
)

ROOT = Path(__file__).resolve().parent
TEMPLATES = ROOT / "templates"
OUTPUT = ROOT / "output"


def build_report(ticker: str) -> tuple[Path, Path]:
    ticker = ticker.upper()
    print(f"Fetching {ticker}...")
    company = fetch_company(ticker)
    info = company["info"]

    print("Computing ratios and key facts...")
    ratios = compute_ratios(info)
    key_facts = build_key_facts(info)
    officers = extract_officers(company["officers"])
    toelichting = build_toelichting(info, ratios)

    print("Building charts...")
    price_img = price_chart(company["history"])
    revenue_img = revenue_chart(revenue_series(company["financials"]))

    print("Fetching peers...")
    peers_raw = fetch_peers(get_peers(ticker))
    peers = format_peers(peers_raw)

    from src.transform import _money, _num, _pct
    self_metrics = {
        "pe": _num(safe_get(info, "trailingPE", None)),
        "pb": _num(safe_get(info, "priceToBook", None)),
        "roe": _pct(safe_get(info, "returnOnEquity", None)),
        "dividend_yield": _pct(safe_get(info, "dividendYield", None)),
    }

    context = {
        "ticker": ticker,
        "company_name": safe_get(info, "longName", ticker),
        "report_date": date.today().isoformat(),
        "key_facts": key_facts,
        "toelichting": toelichting,
        "officers": officers,
        "price_chart_img": price_img,
        "revenue_chart_img": revenue_img,
        "ratios": ratios,
        "peers": peers,
        "self_metrics": self_metrics,
        "news": format_news(company["news"]),
    }

    html_path = OUTPUT / f"{ticker}_report.html"
    pdf_path = OUTPUT / f"{ticker}_report.pdf"

    print(f"Rendering HTML -> {html_path}")
    render_html(context, TEMPLATES, html_path)

    print(f"Rendering PDF -> {pdf_path}")
    try:
        html_to_pdf(html_path, pdf_path)
    except Exception as e:
        print(f"PDF generation failed: {e}")
        print("HTML output is still available.")
        return html_path, None

    return html_path, pdf_path


if __name__ == "__main__":
    ticker = sys.argv[1] if len(sys.argv) > 1 else "JPM"
    html, pdf = build_report(ticker)
    print(f"\nDone.\n  HTML: {html}\n  PDF:  {pdf}")
