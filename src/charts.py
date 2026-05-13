"""Matplotlib chart generation. Returns base64 PNGs to embed directly in HTML."""

from __future__ import annotations

import base64
import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

PAPER = "#ede4cc"
INK = "#1a1714"
INK_FAINT = "#7a7269"
OXBLOOD = "#7a1f1f"
OXBLOOD_SOFT = "#9a3030"
RULE_SOFT = "#b8ad94"


def _fig_to_base64(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=140, bbox_inches="tight", facecolor=PAPER)
    plt.close(fig)
    buf.seek(0)
    return "data:image/png;base64," + base64.b64encode(buf.read()).decode("ascii")


def _style_axes(ax):
    ax.set_facecolor(PAPER)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color(INK)
        ax.spines[spine].set_linewidth(0.6)
    ax.tick_params(colors=INK_FAINT, labelsize=8, length=2, width=0.4)
    ax.grid(True, color=RULE_SOFT, linewidth=0.4, linestyle=":")
    ax.set_axisbelow(True)


def price_chart(history) -> str:
    """5-year daily close line + volume bars beneath. Returns base64 PNG data URI."""
    if history is None or history.empty:
        fig, ax = plt.subplots(figsize=(9, 3.5), facecolor=PAPER)
        ax.set_facecolor(PAPER)
        ax.text(0.5, 0.5, "No price history available", ha="center", va="center",
                color=INK_FAINT, fontstyle="italic")
        ax.axis("off")
        return _fig_to_base64(fig)

    fig, (ax_price, ax_vol) = plt.subplots(
        2, 1, figsize=(9, 4.2),
        gridspec_kw={"height_ratios": [3, 1], "hspace": 0.08},
        sharex=True, facecolor=PAPER,
    )

    ax_price.plot(history.index, history["Close"], color=OXBLOOD, linewidth=1.2)
    ax_price.fill_between(history.index, history["Close"], color=OXBLOOD, alpha=0.06)
    ax_price.set_ylabel("Close ($)", fontsize=8.5, color=INK_FAINT, labelpad=6)
    _style_axes(ax_price)

    ax_vol.bar(history.index, history["Volume"], color=INK, width=1.0, alpha=0.45,
               edgecolor="none")
    ax_vol.set_ylabel("Volume", fontsize=8.5, color=INK_FAINT, labelpad=6)
    _style_axes(ax_vol)

    return _fig_to_base64(fig)


def revenue_chart(revenue_pairs: list[tuple[str, float]]) -> str:
    """Bar chart for last 4 fiscal years of revenue."""
    if not revenue_pairs:
        fig, ax = plt.subplots(figsize=(6, 3), facecolor=PAPER)
        ax.set_facecolor(PAPER)
        ax.text(0.5, 0.5, "No revenue data available", ha="center", va="center",
                color=INK_FAINT, fontstyle="italic")
        ax.axis("off")
        return _fig_to_base64(fig)

    years = [y for y, _ in revenue_pairs]
    values = [v / 1e9 for _, v in revenue_pairs]

    fig, ax = plt.subplots(figsize=(6, 3.2), facecolor=PAPER)
    bars = ax.bar(years, values, color=OXBLOOD, width=0.55, edgecolor=INK, linewidth=0.4)
    ax.set_ylabel("Revenue ($B)", fontsize=8.5, color=INK_FAINT, labelpad=6)
    _style_axes(ax)
    ax.grid(False, axis="x")

    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, val, f"{val:,.1f}",
                ha="center", va="bottom", fontsize=8.5, color=INK,
                fontfamily="monospace")

    ax.margins(y=0.20)
    return _fig_to_base64(fig)
