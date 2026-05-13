import pandas as pd

from src.transform import (
    compute_ratios,
    extract_officers,
    is_bank,
    revenue_series,
)


def test_is_bank_true_for_bank_industry():
    info = {"sector": "Financial Services", "industry": "Banks—Diversified"}
    assert is_bank(info) is True


def test_is_bank_false_for_tech():
    info = {"sector": "Technology", "industry": "Software"}
    assert is_bank(info) is False


def test_compute_ratios_marks_bank_liquidity_na():
    info = {
        "sector": "Financial Services",
        "industry": "Banks—Diversified",
        "currentRatio": 1.5,
        "trailingPE": 12.0,
        "returnOnEquity": 0.15,
    }
    r = compute_ratios(info)
    assert r["liquidity"]["Current ratio"] == "N/A"
    assert r["solvency"]["Debt / Equity"] == "N/A"
    assert r["valuation"]["P/E (trailing)"] == "12.00"
    assert r["profitability"]["ROE"] == "15.00%"
    assert r["is_bank"] is True


def test_compute_ratios_non_bank_shows_liquidity():
    info = {
        "sector": "Technology",
        "industry": "Software",
        "currentRatio": 2.5,
        "quickRatio": 1.8,
        "trailingPE": 30.0,
    }
    r = compute_ratios(info)
    assert r["liquidity"]["Current ratio"] == "2.50"
    assert r["liquidity"]["Quick ratio"] == "1.80"
    assert r["is_bank"] is False


def test_compute_ratios_missing_fields_become_na():
    r = compute_ratios({"sector": "Technology", "industry": "Software"})
    assert r["valuation"]["P/E (trailing)"] == "N/A"
    assert r["profitability"]["ROE"] == "N/A"


def test_extract_officers_finds_ceo_and_cfo():
    officers = [
        {"name": "Alice", "title": "Chief Executive Officer (CEO)", "age": 60},
        {"name": "Bob", "title": "Chief Financial Officer (CFO)", "age": 55},
        {"name": "Carol", "title": "COO", "age": 50},
    ]
    r = extract_officers(officers)
    assert r["ceo"]["name"] == "Alice"
    assert r["cfo"]["name"] == "Bob"


def test_extract_officers_missing_returns_none():
    r = extract_officers([])
    assert r["ceo"] is None
    assert r["cfo"] is None


def test_revenue_series_returns_last_4_years_sorted():
    df = pd.DataFrame(
        {pd.Timestamp("2020"): 100.0, pd.Timestamp("2021"): 110.0,
         pd.Timestamp("2022"): 120.0, pd.Timestamp("2023"): 130.0,
         pd.Timestamp("2024"): 140.0},
        index=["Total Revenue"],
    )
    pairs = revenue_series(df)
    assert len(pairs) == 4
    assert pairs[0][0] == "2021"
    assert pairs[-1][0] == "2024"
    assert pairs[-1][1] == 140.0


def test_revenue_series_empty_input():
    assert revenue_series(None) == []
    assert revenue_series(pd.DataFrame()) == []
