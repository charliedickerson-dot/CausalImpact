"""Data validation utilities for CIUR."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, List, Sequence

import pandas as pd


@dataclass
class ValidationReport:
    """Structured representation of validation warnings and errors."""

    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def add_error(self, message: str) -> None:
        self.errors.append(message)

    def add_warning(self, message: str) -> None:
        self.warnings.append(message)

    def to_dict(self) -> dict:
        return {"errors": self.errors, "warnings": self.warnings}


class DataValidationError(RuntimeError):
    """Raised when validation detects blocking issues."""


def _check_required_columns(df: pd.DataFrame, columns: Iterable[str], report: ValidationReport) -> None:
    missing = [col for col in columns if col not in df.columns]
    if missing:
        report.add_error(f"Missing required columns: {', '.join(missing)}")


def _check_date_contiguity(dates: pd.Series, report: ValidationReport) -> None:
    sorted_dates = dates.sort_values()
    inferred_freq = pd.infer_freq(sorted_dates)
    if inferred_freq is None:
        report.add_warning("Could not infer a regular date frequency; gaps may be present.")


def _check_pre_post_windows(pre_period: Sequence[str], post_period: Sequence[str], report: ValidationReport) -> None:
    pre_start, pre_end = pd.to_datetime(pre_period[0]), pd.to_datetime(pre_period[1])
    post_start, post_end = pd.to_datetime(post_period[0]), pd.to_datetime(post_period[1])
    if pre_end >= post_start:
        report.add_error("Pre-period must end before post-period begins.")
    if (pre_end - pre_start).days < 30:
        report.add_warning("Pre-period is shorter than recommended 30 days.")
    if (post_end - post_start).days < 15:
        report.add_warning("Post-period is shorter than recommended 15 days.")


def _check_duplicates(df: pd.DataFrame, date_col: str, report: ValidationReport) -> None:
    if df.duplicated(subset=[date_col]).any():
        report.add_warning("Duplicate dates found; consider aggregating prior to modeling.")


def validate_input_data(df: pd.DataFrame, config) -> ValidationReport:
    """Validate inputs before modeling."""

    report = ValidationReport()
    required_cols = [config.date_col, config.metric_col, *config.control_cols]
    _check_required_columns(df, required_cols, report)

    if report.errors:
        return report

    _check_date_contiguity(df[config.date_col], report)
    _check_pre_post_windows(config.pre_period, config.post_period, report)
    _check_duplicates(df, config.date_col, report)

    if df[config.metric_col].isna().any():
        report.add_warning(f"Outcome column '{config.metric_col}' contains missing values.")

    for col in config.control_cols:
        if df[col].isna().any():
            report.add_warning(f"Control column '{col}' contains missing values.")

    return report


__all__ = [
    "ValidationReport",
    "DataValidationError",
    "validate_input_data",
]
