# Aandeel-dashnboard — Equity Tear Sheet Generator

A Python pipeline that turns a Yahoo Finance ticker into an editorial-grade one-page equity tear sheet, delivered as both a styled HTML page and a matching PDF. Designed for Google Colab; runs anywhere Python does.

**Default test company:** JP Morgan Chase (`JPM`). The pipeline works for any ticker on Yahoo Finance.

---

## What it produces

For a given ticker the pipeline emits two files into `output/`:

- `{TICKER}_report.html` — standalone HTML (charts embedded as base64, fonts pulled from Google Fonts)
- `{TICKER}_report.pdf` — pixel-equivalent PDF rendered from the same HTML

A single Jinja2 template is the source of truth for both — they are visually identical by design.

## Sections in the report

1. **Masthead** — company name, ticker, sector dateline
2. **Key facts strip** — sector, industry, market cap, CIK, employees
3. **Why & how (Toelichting)** — auto-generated two-column narrative with drop cap
4. **Leadership** — CEO + CFO
5. **Price history** — 5-year daily close with volume
6. **Revenue** — last 4 fiscal years
7. **Key ratios** — Liquidity, Solvency, Profitability, Valuation (with banking caveat when applicable)
8. **Peer comparison** — hardcoded peer list per ticker, side by side
9. **Recent dispatches** — top 5 news headlines
10. **Colophon** — sources, disclaimer

---

## Architecture

```
notebook (main.ipynb)  ── orchestrates
        │
        ▼
src/
  fetch.py        yfinance API calls + safe_get helper
  transform.py    cleaning, ratios, bank detection, formatting
  toelichting.py  why/how narrative builder
  charts.py       matplotlib → base64 PNG
  render.py       Jinja2 → HTML
  pdf.py          WeasyPrint HTML → PDF

config/peers.py   {"JPM": ["BAC","WFC","C","GS","MS"], ...}

templates/
  report.html.j2  Jinja2 template
  report.css      editorial broadsheet styling

output/           generated reports land here
```

The notebook is a thin orchestrator. All logic lives in `src/` modules so anything is reusable, testable, and easy to swap.

---

## Design choices

### Data choices

| Field | Decision | Why |
|---|---|---|
| **KVK** (Dutch Chamber of Commerce nr.) | Dropped, replaced by **CIK** | JP Morgan is US-listed and has no KVK; CIK is the equivalent SEC identifier |
| **FAQ** | Dropped entirely | Yahoo Finance has no such field; faking it adds noise |
| **Toelichting (why & how)** | Auto-generated from `longBusinessSummary` + sector/industry/employees/marketcap/ROE/growth | No manual writing per company; runs unattended |
| **Comps (peers)** | Hardcoded peer list per ticker in `config/peers.py` | Yahoo's "similar companies" is unreliable; curated peers give a stable comp table |
| **Price chart** | 5-year daily close + volume | "Overall look of the company" — a single chart that summarises trajectory |
| **News** | Top 5 headlines, title + source + date + link | Compact, scannable, no fluff |
| **Ratios** | Full set (Liquidity, Solvency, Profitability, Valuation, ~12 ratios) | Banks get a footnote because liquidity / debt-equity ratios don't apply to their balance-sheet structure |

### Engineering choices

- **HTML → PDF via WeasyPrint** — one Jinja2 template renders both outputs. No double-coding, no drift.
- **Notebook + reusable modules** — keeps Colab cells small while putting real logic in `src/` where it can be tested.
- **`safe_get` helper** — every yfinance field goes through it, so missing data renders as "N/A" instead of crashing.
- **Per-peer try/except** — a single bad peer doesn't poison the whole comps table; it logs a warning and continues.
- **Bank detection** — `is_bank()` inspects sector + industry. If the company is a bank, liquidity and debt/equity ratios are explicitly "N/A" and a footnote explains why.
- **Pinned dependencies** — `requirements.txt` floors the versions to keep the pipeline reproducible.

### Visual design

The report is styled like an **editorial financial broadsheet** — closer to the *Financial Times* weekend edition crossed with a private-bank pitchbook than a generic corporate dashboard. The goal: a document that feels printed, archival, and considered, rather than another navy-and-Inter SaaS report.

**Typography**
- **Fraunces** (variable serif with optical sizing) for display — distinctive, characterful
- **IBM Plex Sans** for body — refined, neutral, pairs well with Fraunces
- **IBM Plex Mono** for data, labels, and tabular numerals — financial-statement feel
- All numbers use tabular numerals (`font-feature-settings: "tnum"`) so columns align

**Palette**
- Cream paper `#f4ecd8` background — warm, not generic white
- Deep ink `#1a1714` for text
- Oxblood `#7a1f1f` as a single accent — used sparingly, the way the FT uses salmon-pink
- Soft gold `#a87f3a` to highlight the self-row in the comp table
- No navy. No SaaS teal. No purple gradients.

**Layout & detail**
- Tombstone strip on the left of the masthead with rotated ticker
- Roman-numeral chapter marks on every section heading (I., II., III. …)
- Drop cap on the toelichting narrative; two-column justified text with a hairline column rule
- Tables styled like financial statements: top double rule, hairline body, no vertical lines
- Self-row in the peer table is gold-tinted with a `▸` glyph in front of the ticker
- SVG noise grain overlay (`mix-blend-mode: multiply`) for paper texture
- Double-rule footer, italic Fraunces disclaimer

---

## Running the pipeline

### In Google Colab

1. Upload the project (or `git clone` it)
2. Open `main.ipynb`
3. Run cell 1 — installs system libs (`libpango`, `libcairo`) and Python deps
4. Set `TICKER = 'JPM'` (or any other ticker) in cell 2
5. Run remaining cells — HTML and PDF previews appear inline

### Locally (Python 3.11+)

```bash
pip install -r requirements.txt
python build_report.py JPM
```

Outputs land in `output/JPM_report.html` and `output/JPM_report.pdf`.

> **Note on PDF on Windows:** WeasyPrint needs GTK3 system libraries (Pango/Cairo). On Windows these are non-trivial to install; the orchestrator degrades gracefully and still produces the HTML. PDF generation is fully supported on Colab and Linux.

### Running tests

```bash
pytest tests/ -v
```

19 tests cover `safe_get`, ratio computation, bank detection, officer extraction, revenue parsing, and toelichting placeholder safety.

---

## Adding a new ticker

1. Add it to `config/peers.py` with a 4–6 peer list:
   ```python
   PEERS = {
       "JPM": ["BAC", "WFC", "C", "GS", "MS"],
       "YOUR_TICKER": ["PEER1", "PEER2", ...],
   }
   ```
2. Run `python build_report.py YOUR_TICKER`

If no peer list exists for a ticker, the comp table will just show the company itself.

---

## Project layout

```
Aandeel-dashnboard/
├── main.ipynb                          Colab orchestrator
├── build_report.py                     CLI entry point
├── requirements.txt                    pinned deps
├── README.md                           this file
├── src/
│   ├── fetch.py                        yfinance wrappers
│   ├── transform.py                    ratios + formatting
│   ├── toelichting.py                  narrative builder
│   ├── charts.py                       matplotlib charts
│   ├── render.py                       Jinja2 rendering
│   └── pdf.py                          WeasyPrint
├── config/peers.py                     peer lists
├── templates/
│   ├── report.html.j2                  Jinja2 template
│   └── report.css                      editorial styling
├── tests/                              19 pytest cases
├── docs/superpowers/specs/             design specs
└── output/                             generated reports
```

---

## Disclaimer

For informational purposes only. **Not investment advice.** Data is fetched live from Yahoo Finance and may be delayed, incomplete, or inaccurate.
