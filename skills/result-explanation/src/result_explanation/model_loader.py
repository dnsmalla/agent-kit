"""Load an .lp/.mps model via gurobipy (read-only; no solve)."""

from __future__ import annotations

import logging
from pathlib import Path

import gurobipy as gp

log = logging.getLogger(__name__)


def load_model(lp_path: str | Path) -> gp.Model:
    path = Path(lp_path)
    if not path.exists():
        raise FileNotFoundError(f"Model file not found: {path}")
    env = gp.Env(empty=True)
    env.setParam("OutputFlag", 0)
    env.start()
    model = gp.read(str(path), env=env)
    log.info(
        "Loaded %s: %d vars, %d linear constrs",
        path.name,
        model.NumVars,
        model.NumConstrs,
    )
    return model


def model_summary(model: gp.Model) -> dict:
    """Compact size/type summary for the facts file."""
    return {
        "n_vars": model.NumVars,
        "n_int_vars": model.NumIntVars,
        "n_bin_vars": model.NumBinVars,
        "n_linear_constrs": model.NumConstrs,
        "n_quad_constrs": model.NumQConstrs,
        "n_sos": model.NumSOS,
        "n_gen_constrs": model.NumGenConstrs,
        "is_mip": bool(model.IsMIP),
        "obj_sense": "minimize" if model.ModelSense == gp.GRB.MINIMIZE else "maximize",
        "obj_constant": model.ObjCon,
    }
