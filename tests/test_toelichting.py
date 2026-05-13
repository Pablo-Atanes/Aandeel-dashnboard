import re

from src.toelichting import build_toelichting


def test_toelichting_renders_with_full_data():
    info = {
        "longName": "JPMorgan Chase & Co.",
        "sector": "Financial Services",
        "industry": "Banks—Diversified",
        "fullTimeEmployees": 309926,
        "marketCap": 700_000_000_000,
        "longBusinessSummary": "JPMorgan Chase & Co. operates as a financial services company. It operates through four segments. The company offers consumer banking products.",
        "revenueGrowth": 0.12,
    }
    ratios = {"profitability": {"ROE": "15.00%"}}
    text = build_toelichting(info, ratios)
    assert "JPMorgan Chase" in text
    assert "Financial Services" in text
    assert "309,926" in text
    assert "$700.0 billion" in text
    assert "15.00%" in text


def test_toelichting_has_no_unfilled_placeholders():
    info = {
        "longName": "Test Corp",
        "sector": "Tech",
        "industry": "Software",
        "fullTimeEmployees": 1000,
        "marketCap": 5e9,
        "longBusinessSummary": "Test Corp makes software.",
        "revenueGrowth": 0.05,
    }
    ratios = {"profitability": {"ROE": "10.00%"}}
    text = build_toelichting(info, ratios)
    # No leftover Python format placeholders
    assert not re.search(r"\{[a-zA-Z_]+\}", text)


def test_toelichting_handles_missing_fields_gracefully():
    info = {}
    ratios = {"profitability": {"ROE": "N/A"}}
    text = build_toelichting(info, ratios)
    assert isinstance(text, str)
    assert len(text) > 0
    assert not re.search(r"\{[a-zA-Z_]+\}", text)


def test_toelichting_handles_empty_summary():
    info = {
        "longName": "X Corp",
        "sector": "Tech",
        "industry": "SaaS",
        "fullTimeEmployees": 50,
        "marketCap": 1e8,
        "longBusinessSummary": "",
    }
    ratios = {"profitability": {"ROE": "5.00%"}}
    text = build_toelichting(info, ratios)
    assert "not disclosed" in text.lower()
