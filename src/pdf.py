"""HTML → PDF via WeasyPrint."""

from __future__ import annotations

from pathlib import Path


def html_to_pdf(html_path: str | Path, pdf_path: str | Path) -> Path:
    from weasyprint import HTML

    html_path = Path(html_path)
    pdf_path = Path(pdf_path)
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    HTML(filename=str(html_path)).write_pdf(str(pdf_path))
    return pdf_path
