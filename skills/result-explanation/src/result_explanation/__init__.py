"""Result-explanation engine: explain WHY an optimization run produced its result.

A Python engine does the heavy lifting (parse LP, read solution from output
files, compute binding constraints algebraically, trace RHS values back to
input Excel cells, break down the objective). It emits a compact ``facts.json``
sized for an LLM summarizer subagent, plus a Markdown report with a narrative
placeholder.
"""

__version__ = "0.1.0"

from .analyzer import run_analysis

__all__ = ["run_analysis", "__version__"]
