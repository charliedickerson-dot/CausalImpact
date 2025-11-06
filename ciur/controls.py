"""Control selection heuristics."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Tuple

import pandas as pd


@dataclass
class ControlCandidate:
    name: str
    score: float
    rolling_corr_mean: float
    rolling_corr_std: float


def _stable_corr_score(series: pd.Series, target: pd.Series, window: int = 14) -> Tuple[float, float, float]:
    aligned_target, aligned_series = target.align(series, join="inner")
    if aligned_series.size < window:
        return float("nan"), float("nan"), float("nan")
    rolling = aligned_series.rolling(window).corr(aligned_target).dropna().abs()
    if rolling.empty:
        return float("nan"), float("nan"), float("nan")
    mean = float(rolling.mean())
    std = float(rolling.std())
    score = mean - std
    return score, mean, std


def suggest_controls(
    df: pd.DataFrame,
    *,
    date_col: str,
    market_col: str,
    metric_col: str,
    treated_market: str,
    pre_period: Tuple[str, str],
    k: int = 5,
    min_corr: float = 0.6,
) -> List[ControlCandidate]:
    """Suggest control markets ranked by rolling-correlation stability."""

    working = df.copy()
    working[date_col] = pd.to_datetime(working[date_col])
    start, end = pd.to_datetime(pre_period[0]), pd.to_datetime(pre_period[1])
    mask = (working[date_col] >= start) & (working[date_col] <= end)
    wide = working.loc[mask].pivot(index=date_col, columns=market_col, values=metric_col).sort_index()

    if treated_market not in wide.columns:
        raise ValueError(f"Treated market '{treated_market}' not present in data")

    target = wide[treated_market]
    candidates: List[ControlCandidate] = []
    for name in wide.columns:
        if name == treated_market:
            continue
        score, mean_corr, std_corr = _stable_corr_score(wide[name], target)
        if pd.isna(score):
            continue
        if mean_corr < min_corr:
            continue
        candidates.append(ControlCandidate(name=name, score=score, rolling_corr_mean=mean_corr, rolling_corr_std=std_corr))

    candidates.sort(key=lambda c: c.score, reverse=True)
    return candidates[:k]


def format_candidates(candidates: Iterable[ControlCandidate]) -> List[dict]:
    """Return candidates as serialisable dictionaries."""

    return [
        {
            "name": candidate.name,
            "score": candidate.score,
            "rolling_corr_mean": candidate.rolling_corr_mean,
            "rolling_corr_std": candidate.rolling_corr_std,
        }
        for candidate in candidates
    ]


__all__ = ["ControlCandidate", "suggest_controls", "format_candidates"]
