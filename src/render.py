"""Jinja2 HTML rendering."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape


def render_html(context: dict, template_dir: str | Path, output_path: str | Path) -> Path:
    template_dir = Path(template_dir)
    output_path = Path(output_path)

    env = Environment(
        loader=FileSystemLoader(str(template_dir)),
        autoescape=select_autoescape(["html"]),
    )
    template = env.get_template("report.html.j2")

    css_text = (template_dir / "report.css").read_text(encoding="utf-8")
    context = {**context, "css": css_text}

    html = template.render(**context)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
    return output_path
