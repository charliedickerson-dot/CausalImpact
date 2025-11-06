"""Typer-based CLI entrypoint for CIUR."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import pandas as pd
import typer
import yaml

from .ci_engine import CIConfig, run_causal_impact
from .reporting import render_html

app = typer.Typer(help="Causal Impact Upload-to-Report (CIUR)")


@app.command()
def run(config_path: Path = typer.Argument(..., exists=True, readable=True)) -> None:
    """Run a causal impact analysis from a YAML configuration."""

    cfg = _load_config(config_path)
    df = _load_dataframe(Path(cfg["input_path"]))

    config = CIConfig(
        date_col=cfg["date_col"],
        metric_col=cfg["metric_col"],
        control_cols=cfg.get("control_cols", []),
        pre_period=tuple(cfg["pre_period"]),
        post_period=tuple(cfg["post_period"]),
        output_dir=cfg.get("output_dir", "artifacts"),
    )

    meta: Dict[str, Any] = {
        "treated_label": cfg.get("treated_label"),
        "notes": cfg.get("notes"),
        "data_window": cfg.get("data_window"),
    }

    result = run_causal_impact(df=df, config=config, meta=meta)
    impact_dir = Path(cfg.get("output_dir", "artifacts"))
    impact_dir.mkdir(parents=True, exist_ok=True)

    html_path = render_html(
        summary_short=result.summary_short,
        summary_report=result.summary_report,
        figure_path=str(result.figure_path),
        meta={**meta, "validation": result.validation.to_dict(), "stats": result.stats},
        template_dir=cfg.get("template_dir", Path("templates")),
        output_dir=cfg.get("report_dir", Path("reports")),
        output_name=f"{cfg.get('run_id', 'report')}.html",
    )

    stats_path = impact_dir / "impact.json"
    _write_json(stats_path, result.to_dict())

    typer.echo(f"Report written to {html_path}")
    typer.echo(f"Impact stats written to {stats_path}")


def _load_config(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def _load_dataframe(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path)
    if path.suffix.lower() in {".xls", ".xlsx"}:
        return pd.read_excel(path)
    raise typer.BadParameter("Only CSV and Excel uploads are supported.")


def _write_json(path: Path, payload: Dict[str, Any]) -> None:
    import json

    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, default=str)


if __name__ == "__main__":
    app()
