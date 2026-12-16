"""Repeated MLB game IDs and the ranking of two simple hit forecasts.

Run ``python3 -m audit`` from the repository root to recompute the main figures
from ``audit/hits.csv`` with the Python 3.9+ standard library.

The information used here was obtained free of charge from and is copyrighted by
Retrosheet. Interested parties may contact Retrosheet at "www.retrosheet.org".
SmartStake (2026) MLB player props, CC BY 4.0.
"""

from .score import DEFAULT, Hit, Score, pairs, read, summarize, validate

__all__ = ["DEFAULT", "Hit", "Score", "pairs", "read", "summarize", "validate"]
