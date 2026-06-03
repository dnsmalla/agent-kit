"""
_utils.py
─────────
Small helpers shared across step modules. Kept private to the package.
"""

from __future__ import annotations

_SENSE_MAP: dict[str, str] = {"<": "<=", ">": ">=", "=": "="}


def sense_symbol(sense_char: str) -> str:
    """Translate Gurobi's single-character sense into a readable operator.

    Gurobi returns '<', '>', or '=' for Constr.Sense; the reports and
    classifier need the familiar '<=', '>=', '=' strings.
    """
    return _SENSE_MAP.get(sense_char, sense_char)
