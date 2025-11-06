from __future__ import annotations

import pandas as pd

from ciur.ci_engine import CIConfig, prepare_matrix


def test_prepare_matrix_infers_frequency_daily(tmp_path):
    df = pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=5, freq="D"),
            "metric": range(5),
            "control_a": range(5, 10),
        }
    )

    config = CIConfig(
        date_col="date",
        metric_col="metric",
        control_cols=["control_a"],
        pre_period=("2024-01-01", "2024-01-03"),
        post_period=("2024-01-04", "2024-01-05"),
    )

    matrix, pre, post = prepare_matrix(
        df,
        config.date_col,
        config.metric_col,
        config.control_cols,
        config.pre_period,
        config.post_period,
    )

    assert matrix.index.freqstr == "D"
    assert pre[0].strftime("%Y-%m-%d") == "2024-01-01"
    assert post[1].strftime("%Y-%m-%d") == "2024-01-05"
