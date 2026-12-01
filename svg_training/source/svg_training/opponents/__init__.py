"""Opponent strategies. Scripted opponents read only the observation (see scripted.py); make_strategy also loads a
stand-in run folder (learned.py, imported only then)."""
from .scripted import REGISTRY, make_strategy
from . import height_scripts  # noqa: F401  (STE L2.8b: adds the height scripts to REGISTRY; scripted.py stays pinned)

__all__ = ["REGISTRY", "make_strategy"]
