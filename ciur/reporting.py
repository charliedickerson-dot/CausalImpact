"""Report generation utilities."""
from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping

from jinja2 import Environment, FileSystemLoader, select_autoescape


def _environment(template_dir: str | Path) -> Environment:
    return Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )


def render_html(
    *,
    summary_short: str,
    summary_report: str,
    figure_path: str,
    meta: Mapping[str, Any],
    template_dir: str | Path = "templates",
    template_name: str = "report.html.j2",
    output_dir: str | Path = "reports",
    output_name: str = "report.html",
) -> Path:
    """Render the HTML report and return the output path."""

    env = _environment(template_dir)
    template = env.get_template(template_name)
    generated_at = datetime.utcnow().isoformat() + "Z"

    output_directory = Path(output_dir)
    output_directory.mkdir(parents=True, exist_ok=True)
    output_path = output_directory / output_name

    figure_candidate = Path(figure_path)
    if not figure_candidate.is_absolute():
        try:
            figure_display_path = str(Path(os.path.relpath(figure_candidate, start=output_directory)))
        except ValueError:
            figure_display_path = str(figure_candidate)
    else:
        figure_display_path = str(figure_candidate)

    html = template.render(
        generated_at=generated_at,
        summary_short=summary_short,
        summary_report=summary_report,
        fig_path=figure_display_path,
        meta=meta,
    )

    output_path.write_text(html, encoding="utf-8")
    return output_path


__all__ = ["render_html"]
