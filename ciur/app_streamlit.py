"""Streamlit UI for CIUR."""
from __future__ import annotations

from typing import Any, Dict

import pandas as pd
import streamlit as st

from .ci_engine import CIConfig, run_causal_impact
from .reporting import render_html


def _load_dataframe(upload) -> pd.DataFrame:
    if upload.name.lower().endswith(".csv"):
        return pd.read_csv(upload)
    if upload.name.lower().endswith((".xls", ".xlsx")):
        return pd.read_excel(upload)
    raise ValueError("Only CSV or Excel files are supported.")


st.set_page_config(page_title="CIUR – Causal Impact Upload-to-Report", layout="wide")
st.title("Causal Impact Upload-to-Report")

with st.sidebar:
    st.header("Configuration")
    file = st.file_uploader("Upload CSV/XLSX", type=["csv", "xls", "xlsx"], accept_multiple_files=False)

if file:
    df = _load_dataframe(file)
    st.subheader("Preview")
    st.dataframe(df.head())

    date_col = st.selectbox("Date column", options=df.columns)
    metric_col = st.selectbox("Outcome (metric)", options=df.columns)
    control_candidates = [col for col in df.columns if col not in (date_col, metric_col)]
    control_cols = st.multiselect("Control columns", options=control_candidates)

    pre_period = st.date_input("Pre-period", [])
    post_period = st.date_input("Post-period", [])

    output_dir = st.text_input("Artifacts directory", value="artifacts")
    report_dir = st.text_input("Reports directory", value="reports")
    run_id = st.text_input("Run identifier", value="streamlit_run")

    if st.button("Run analysis"):
        if len(pre_period) != 2 or len(post_period) != 2:
            st.error("Please select start and end dates for both periods.")
        else:
            config = CIConfig(
                date_col=date_col,
                metric_col=metric_col,
                control_cols=control_cols,
                pre_period=(pre_period[0].isoformat(), pre_period[1].isoformat()),
                post_period=(post_period[0].isoformat(), post_period[1].isoformat()),
                output_dir=output_dir,
            )

            meta: Dict[str, Any] = {
                "run_source": "streamlit",
                "uploaded_file": file.name,
            }

            with st.spinner("Running CausalImpact..."):
                result = run_causal_impact(df, config, meta=meta)

            report_path = render_html(
                summary_short=result.summary_short,
                summary_report=result.summary_report,
                figure_path=str(result.figure_path),
                meta={**meta, "validation": result.validation.to_dict(), "stats": result.stats},
                output_dir=report_dir,
                output_name=f"{run_id}.html",
            )

            st.success(f"Analysis completed. Report saved to {report_path}")
            st.subheader("Executive summary")
            st.code(result.summary_short)

            st.subheader("Detailed report")
            st.code(result.summary_report)

            st.subheader("Diagnostics")
            st.json(result.validation.to_dict())

            st.subheader("Plot")
            st.image(str(result.figure_path))

            st.download_button(
                "Download stats JSON",
                data=str(result.to_dict()),
                file_name="impact.json",
                mime="application/json",
            )
else:
    st.info("Upload a file to get started.")
