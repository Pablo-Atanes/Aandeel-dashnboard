# Equity Tear Sheet — Design Spec

**Date:** 2026-05-13
**Target test company:** JP Morgan Chase (JPM)
**Output:** Single HTML page + matching PDF, generated from Python in Google Colab

---

## Context

The user wants a one-page equity tear sheet for a public company, pulled live from Yahoo Finance via the `yfinance` Python library and rendered as both a styled HTML page and a matching PDF. JPM is the first test company; the pipeline must support any ticker.

## Goals

- Single Jinja2 HTML template is the source of truth for both HTML and PDF
- Visual style: corporate / equity-research (clean white, navy accent, serif headings)
- Pipeline runs end-to-end from a Colab notebook with one parameter (`TICKER`)
- Code organized into reusable Python modules; notebook is a thin orchestrator

## Non-Goals

- Real-time / streaming data (snapshot only at run time)
- Multi-page reports, technical-analysis indicators beyond price + volume
- Authenticated/paid data sources (Yahoo Finance only)
- Interactive HTML (the HTML is a static, printable page)

---

## Architecture

```
notebook (main.ipynb)  ── orchestrates
        │
        ▼
src/
  fetch.py        yfinance API calls, safe_get helper
  transform.py    cleaning + ratio computation
  toelichting.py  builds the why/how narrative
  charts.py       matplotlib → PNG (base64 embedded)
  render.py       Jinja2 → HTML
  pdf.py          WeasyPrint HTML → PDF

config/
  peers.py        {"JPM": ["BAC","WFC","C","GS","MS"], ...}

templates/
  report.html.j2  Jinja2 template (HTML + inline CSS)
  report.css      print + screen styles

output/
  {TICKER}_report.html
  {TICKER}_report.pdf
```

A single Jinja2 template is rendered to HTML, then WeasyPrint converts the same HTML to PDF. HTML and PDF are visually identical.

---

## Data fields

| Field | Source (`yfinance`) | Notes |
|---|---|---|
| Company name | `info["longName"]` | |
| CIK / SEC ID | `info["cik"]` | US replacement for KVK |
| Ticker | Input parameter | |
| CEO & CFO | `info["companyOfficers"]` filtered by title | |
| Revenue | `Ticker.financials.loc["Total Revenue"]` | Last 4 fiscal years |
| Toelichting | `info["longBusinessSummary"]` + key facts → templated narrative | Auto-built |
| Price history | `Ticker.history(period="5y")` | 5y daily close + volume |
| Ratios | `info` + computed | See below |
| News | `Ticker.news[:5]` | title, publisher, date, link |
| Comps | Hardcoded peer list per ticker | Each peer fetched fresh |

### Ratios (full set, 4 groups)

- **Liquidity:** Current ratio, Quick ratio *(N/A for banks with footnote)*
- **Solvency:** Debt/Equity, Interest coverage *(banking caveat for JPM)*
- **Profitability:** ROE, ROA, Net margin, Operating margin
- **Valuation:** P/E (trailing), P/B, EV/EBITDA, Dividend yield, EPS

### Toelichting auto-build template

> "{longName} is a {sector} company operating in {industry}. With {employees} employees and a market cap of {marketCap}, the business {first 2–3 sentences of longBusinessSummary}. Recent financials show {revenue_yoy}% revenue growth and a return on equity of {roe}%."

---

## Report layout (top → bottom)

1. **Header band** (navy) — company name + ticker + report date
2. **Key facts strip** — Sector | Industry | Market cap | CIK | Employees
3. **Toelichting** — ~150-word auto-generated narrative
4. **Leadership** — CEO + CFO table (name, age)
5. **Price history** — 5y line chart + volume bars
6. **Revenue** — last 4 fiscal years, bar chart
7. **Ratios** — 4 small tables in a 2x2 grid + banking caveat note
8. **Comps** — JPM + 5 peers, columns: Market cap, P/E, P/B, ROE, Dividend yield
9. **News** — 5 items: Date | Source | Headline
10. **Footer** — data source + generation date + disclaimer

## Styling

- White background, navy `#0a2540` accent
- Headings: Georgia (serif)
- Body: system sans-serif (Helvetica fallback)
- Data tables: thin gray rules, right-aligned numbers
- Print CSS: A4, 18mm margins, charts auto-fit
- Bundled font fallback (Georgia + DejaVu) so Colab's headless WeasyPrint renders consistently

---

## Error handling

- `safe_get(info, key, default="N/A")` wraps every yfinance field access
- Empty news list → "No recent news available"
- Comps loop catches per-peer fetch errors and skips that row with a logged warning
- Bank-inapplicable ratios (current/quick, debt/equity) → explicit "N/A" with footnote
- WeasyPrint missing-font fallback bundled

---

## Testing

- `tests/test_fetch.py` — mock yfinance, assert `safe_get` returns defaults on missing keys
- `tests/test_transform.py` — fixture `info` + financials DataFrame → assert ratio computations
- `tests/test_toelichting.py` — assert narrative renders without unfilled `{placeholders}`
- Charts/PDF: visual end-to-end check, no unit tests
- Pytest, runnable locally and from a Colab cell

## End-to-end verification

1. Run the orchestrator notebook with `TICKER = "JPM"`
2. Confirm `output/JPM_report.html` and `output/JPM_report.pdf` exist
3. Open both in Colab preview — visual diff between HTML and PDF should be near-zero
4. Smoke-test with a second ticker (e.g., `AAPL`) to confirm portability

## Dependencies (pinned)

```
yfinance>=0.2.40
pandas>=2.0
matplotlib>=3.7
jinja2>=3.1
weasyprint>=60
pytest>=7.0
```

---

## Decisions log

- **KVK dropped** — JPM is US-listed; replaced with CIK
- **FAQ dropped**; Toelichting = auto-generated why/how narrative
- **Comps** — hardcoded peer list per ticker
- **Pipeline structure** — notebook + reusable `.py` modules (option C)
- **Price chart** — 5y daily close + volume (single overall-look chart)
- **News** — top 5 headlines, title/source/date/link only
- **Ratios** — full set (4 groups, ~12 ratios)
- **PDF engine** — WeasyPrint (HTML → PDF, single source of truth)
- **Visual style** — corporate / equity research
- **Scope** — any ticker, JPM as first test
