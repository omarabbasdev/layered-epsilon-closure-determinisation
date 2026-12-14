"""Layered epsilon-closure determinisation: implementation of the construction
studied in

    M. S. Vural, "Language Bounds, Presentation Dependence, and Prefiltering
    Limits of Layered Epsilon-Closure Determinisation", IEEE Access, vol. 14,
    pp. 183475-183494, 2026. DOI 10.1109/ACCESS.2026.3753568

The code was written from the definitions and equations in the paper.  No file
from the author's Zenodo package was used or adapted.

Modules
-------
automata   epsilon-NFA representation, epsilon closure, random generators
subset     classical subset construction, layered construction (equation 7)
variants   the implementation shortcuts of Section IV-E (equations 11-14)
bounds     the shortcut automata M1, Mc, Minf of Theorem 1 (the sandwich)
compare    exact language comparison by product construction
counting   exact false-positive / false-negative counts by dynamic programming
drawing    small automaton drawing helper (Figure 1 reproduction)
figure1    the paper's four-state example, worked step by step
experiment the headline experiment: retained subsets and false positives
"""

__all__ = [
    "automata",
    "subset",
    "variants",
    "bounds",
    "compare",
    "counting",
    "drawing",
    "figure1",
    "experiment",
]
