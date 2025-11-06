"""CIUR package exports."""

from .ci_engine import CIConfig, CIResult, prepare_matrix, run_causal_impact
from .controls import ControlCandidate, format_candidates, suggest_controls
from .reporting import render_html

__all__ = [
    "CIConfig",
    "CIResult",
    "prepare_matrix",
    "run_causal_impact",
    "ControlCandidate",
    "format_candidates",
    "suggest_controls",
    "render_html",
]
