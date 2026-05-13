"""Yahoo Finance data fetching layer.

All field access goes through ``safe_get`` so a missing yfinance field renders
as "N/A" downstream instead of crashing the pipeline.
"""

from __future__ import annotations

import logging
from typing import Any

import yfinance as yf

log = logging.getLogger(__name__)


def safe_get(d: dict | None, key: str, default: Any = "N/A") -> Any:
    if d is None:
        return default
    value = d.get(key, default)
    if value is None or value == "":
        return default
    return value


def fetch_company(ticker: str) -> dict:
    t = yf.Ticker(ticker)

    info = {}
    try:
        info = t.info or {}
    except Exception as e:
        log.warning("info fetch failed for %s: %s", ticker, e)

    try:
        financials = t.financials
    except Exception as e:
        log.warning("financials fetch failed for %s: %s", ticker, e)
        financials = None

    try:
        history = t.history(period="5y", interval="1d")
    except Exception as e:
        log.warning("history fetch failed for %s: %s", ticker, e)
        history = None

    try:
        news = (t.news or [])[:5]
    except Exception as e:
        log.warning("news fetch failed for %s: %s", ticker, e)
        news = []

    officers = safe_get(info, "companyOfficers", default=[])

    return {
        "ticker": ticker.upper(),
        "info": info,
        "financials": financials,
        "history": history,
        "news": news,
        "officers": officers,
    }


def _peer_snapshot(ticker: str) -> dict:
    t = yf.Ticker(ticker)
    info = t.info or {}
    return {
        "ticker": ticker.upper(),
        "name": safe_get(info, "shortName"),
        "market_cap": safe_get(info, "marketCap"),
        "pe": safe_get(info, "trailingPE"),
        "pb": safe_get(info, "priceToBook"),
        "roe": safe_get(info, "returnOnEquity"),
        "dividend_yield": safe_get(info, "dividendYield"),
    }


def fetch_peers(peer_tickers: list[str]) -> list[dict]:
    rows = []
    for pt in peer_tickers:
        try:
            rows.append(_peer_snapshot(pt))
        except Exception as e:
            log.warning("peer fetch failed for %s, skipping: %s", pt, e)
    return rows
