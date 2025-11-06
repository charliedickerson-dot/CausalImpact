# Causal Impact Upload-to-Report (CIUR)

CIUR automates CausalImpact analyses from standard campaign exports. Upload a CSV/XLSX, define pre/post periods, and receive a narrative report with plots, diagnostics, and machine-readable artifacts.

## Features

- **Data ingestion**: CSV/XLSX upload with validation for required columns, missingness, and recommended window lengths.
- **Control selection**: `controls.suggest_controls` ranks candidate control markets by rolling correlation stability.
- **Model orchestration**: `ci_engine.run_causal_impact` wraps [`tfcausalimpact`](https://pypi.org/project/tfcausalimpact/) and saves plots plus key statistics.
- **Reporting**: HTML report rendered via Jinja2 templates, optional Streamlit UI for interactive runs.
- **CLI**: Typer-based CLI executes runs from a YAML config and emits HTML + JSON artifacts.

## Quickstart

```bash
pip install -r requirements.txt
python -m ciur.cli config.yml
```

See [`sample_data/demo_markets.csv`](sample_data/demo_markets.csv) and the example config below for structure guidance.

```yaml
input_path: ./sample_data/demo_markets.csv
date_col: date
metric_col: metric
control_cols: [Ottawa, QuebecCity]
pre_period: ["2025-01-01", "2025-01-15"]
post_period: ["2025-01-16", "2025-01-31"]
output_dir: artifacts
report_dir: reports
run_id: demo
```

Run the Streamlit UI:

```bash
streamlit run ciur/app_streamlit.py
```

### Docker

Build and run using Docker:

```bash
docker build -t ciur .
docker run --rm -v "$PWD":/app ciur python -m ciur.cli config.yml
```

## License

MIT
