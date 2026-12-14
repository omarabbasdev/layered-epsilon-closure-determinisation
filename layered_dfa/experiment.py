"""The headline experiment: retained subsets and false positives.

For each random epsilon-NFA the script

1. builds the classical DFA (equation 3) and the layered DFA (equation 7),
   counting the subsets each one keeps,
2. compares the two languages exactly by product construction, which must give
   L(M) subset L(D_R) on every instance (soundness, Corollary 2),
3. counts the false positives exactly up to length 12 by dynamic programming,
4. records the saving in subsets, the false-positive rate, and the time each
   construction took.

The summary then reports the saving by automaton size, the false-positive rate
over the instances where it is defined, and how the rate grows with the saving.

This is my own sample and my own generator settings, not a rerun of the paper's
2,500 automata; the paper's numbers are quoted in the README for comparison.
"""

from __future__ import annotations

import csv
import json
import random
import statistics
import time
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from .automata import ENFA, random_label_matrix, random_tabakov_vardi
from .compare import difference_witness
from .counting import exact_counts
from .subset import BudgetExceeded, DFA, classical_dfa, layered_dfa

MAX_LEN = 12
BUDGET = 4000
BIG_BUDGET = 100000


def _build_pair(nfa: ENFA) -> Tuple[DFA, DFA, float, float, bool]:
    """Build both DFAs, with the paper's budget escalation.  Returns timings."""
    budget_hit = False
    try:
        start = time.perf_counter()
        classical = classical_dfa(nfa, budget=BUDGET)
        classical_seconds = time.perf_counter() - start
        start = time.perf_counter()
        layered = layered_dfa(nfa, budget=BUDGET)
        layered_seconds = time.perf_counter() - start
    except BudgetExceeded:
        budget_hit = True
        start = time.perf_counter()
        classical = classical_dfa(nfa, budget=BIG_BUDGET)
        classical_seconds = time.perf_counter() - start
        start = time.perf_counter()
        layered = layered_dfa(nfa, budget=BIG_BUDGET)
        layered_seconds = time.perf_counter() - start
    return classical, layered, classical_seconds, layered_seconds, budget_hit


def measure(nfa: ENFA, max_len: int = MAX_LEN) -> Dict[str, object]:
    """All measurements for one automaton."""
    classical, layered, classical_seconds, layered_seconds, budget_hit = _build_pair(nfa)
    counts = exact_counts(classical, layered, max_len)
    reduction = 100.0 * (1.0 - layered.num_states / classical.num_states)
    witness = difference_witness(classical, layered)  # words the exact DFA accepts and D_R rejects
    return {
        "classical_states": classical.num_states,
        "layered_states": layered.num_states,
        "reduction_pct": reduction,
        "false_positives": counts["false_positives"],
        "false_negatives": counts["false_negatives"],
        "rejected_by_exact": counts["rejected_by_exact"],
        "fpr": counts["fpr"],
        "fnr": counts["fnr"],
        "sound": witness is None,
        "budget_escalated": budget_hit,
        "classical_seconds": classical_seconds,
        "layered_seconds": layered_seconds,
    }


def run_experiment(
    sizes: Sequence[int] = (6, 8, 10, 12, 14),
    alphabet_sizes: Sequence[int] = (2, 3),
    eps_densities: Sequence[float] = (0.2, 0.4, 0.6, 0.8, 1.0),
    reps: int = 3,
    seed: int = 2026,
    max_len: int = MAX_LEN,
    model: str = "label-matrix",
    symbol_density: float = 2.4,
) -> List[Dict[str, object]]:
    """Draw the sample and measure every automaton in it."""
    records: List[Dict[str, object]] = []
    for n in sizes:
        for alphabet_size in alphabet_sizes:
            alphabet = tuple("abcd"[:alphabet_size])
            for eps_density in eps_densities:
                for rep in range(reps):
                    instance_seed = seed + 1000 * n + 100 * alphabet_size + int(eps_density * 10) * 7 + rep
                    rng = random.Random(instance_seed)
                    if model == "tabakov-vardi":
                        nfa = random_tabakov_vardi(rng, n, alphabet, eps_density=eps_density)
                    else:
                        nfa = random_label_matrix(
                            rng, n, alphabet, symbol_density=symbol_density, eps_density=eps_density
                        )
                    record: Dict[str, object] = {
                        "model": model,
                        "n": n,
                        "alphabet_size": alphabet_size,
                        "eps_density": eps_density,
                        "symbol_density": symbol_density,
                        "rep": rep,
                        "seed": instance_seed,
                    }
                    try:
                        record.update(measure(nfa, max_len=max_len))
                    except BudgetExceeded:
                        record.update(
                            {
                                "classical_states": None,
                                "layered_states": None,
                                "reduction_pct": None,
                                "fpr": None,
                                "sound": None,
                                "censored": True,
                            }
                        )
                    records.append(record)
    return records


def _pearson(xs: Sequence[float], ys: Sequence[float]) -> Optional[float]:
    if len(xs) < 3:
        return None
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = sum((x - mx) ** 2 for x in xs) ** 0.5
    dy = sum((y - my) ** 2 for y in ys) ** 0.5
    if dx == 0 or dy == 0:
        return None
    return num / (dx * dy)


def summarise(records: List[Dict[str, object]]) -> Dict[str, object]:
    """Aggregate the records into the numbers reported in the README."""
    usable = [r for r in records if r.get("reduction_pct") is not None]
    defined = [r for r in usable if r.get("fpr") is not None]
    by_size: Dict[int, Dict[str, object]] = {}
    for n in sorted({r["n"] for r in usable}):
        rows = [r for r in usable if r["n"] == n]
        rows_defined = [r for r in rows if r.get("fpr") is not None]
        by_size[n] = {
            "instances": len(rows),
            "mean_classical_states": statistics.mean(r["classical_states"] for r in rows),
            "mean_layered_states": statistics.mean(r["layered_states"] for r in rows),
            "mean_reduction_pct": statistics.mean(r["reduction_pct"] for r in rows),
            "median_reduction_pct": statistics.median(r["reduction_pct"] for r in rows),
            "mean_fpr": (statistics.mean(r["fpr"] for r in rows_defined) if rows_defined else None),
            "instances_with_fpr": len(rows_defined),
        }
    by_eps: Dict[float, Dict[str, object]] = {}
    for e in sorted({r["eps_density"] for r in usable}):
        rows = [r for r in usable if r["eps_density"] == e]
        rows_defined = [r for r in rows if r.get("fpr") is not None]
        by_eps[e] = {
            "instances": len(rows),
            "mean_reduction_pct": statistics.mean(r["reduction_pct"] for r in rows),
            "mean_fpr": (statistics.mean(r["fpr"] for r in rows_defined) if rows_defined else None),
        }
    reductions = [r["reduction_pct"] for r in defined]
    fprs = [r["fpr"] for r in defined]
    fnrs = [r["fnr"] for r in usable if r.get("fnr") is not None]
    return {
        "instances": len(records),
        "instances_measured": len(usable),
        "instances_with_defined_fpr": len(defined),
        "censored": sum(1 for r in records if r.get("censored")),
        "budget_escalated": sum(1 for r in usable if r.get("budget_escalated")),
        "sound_on_all": all(r.get("sound") for r in usable),
        "false_negatives_total": sum(r["false_negatives"] for r in usable),
        "mean_reduction_pct": statistics.mean(r["reduction_pct"] for r in usable),
        "median_reduction_pct": statistics.median(r["reduction_pct"] for r in usable),
        "share_layered_smaller_pct": 100.0
        * sum(1 for r in usable if r["layered_states"] < r["classical_states"])
        / len(usable),
        "share_equal_pct": 100.0
        * sum(1 for r in usable if r["layered_states"] == r["classical_states"])
        / len(usable),
        "mean_fpr": statistics.mean(fprs) if fprs else None,
        "median_fpr": statistics.median(fprs) if fprs else None,
        "mean_fnr": statistics.mean(fnrs) if fnrs else None,
        "pearson_reduction_vs_fpr": _pearson(reductions, fprs),
        "mean_time_ratio": statistics.mean(
            r["layered_seconds"] / r["classical_seconds"] for r in usable if r["classical_seconds"] > 0
        ),
        "by_size": by_size,
        "by_eps_density": by_eps,
    }


def write_csv(records: Iterable[Dict[str, object]], path: str) -> None:
    rows = list(records)
    fields = [
        "model", "n", "alphabet_size", "eps_density", "symbol_density", "rep", "seed",
        "classical_states", "layered_states", "reduction_pct",
        "false_positives", "false_negatives", "rejected_by_exact",
        "fpr", "fnr", "sound", "budget_escalated",
        "classical_seconds", "layered_seconds",
    ]
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def write_json(payload: Dict[str, object], path: str) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True, default=str)


def saving_bins(records: Sequence[Dict[str, object]], width: float = 10.0) -> List[Dict[str, object]]:
    """Group instances by how much the construction saved, for the chart."""
    usable = [r for r in records if r.get("fpr") is not None and r.get("reduction_pct") is not None]
    if not usable:
        return []
    low = min(r["reduction_pct"] for r in usable)
    high = max(r["reduction_pct"] for r in usable)
    start = width * int(low // width)
    bins: List[Dict[str, object]] = []
    edge = start
    while edge <= high:
        rows = [r for r in usable if edge <= r["reduction_pct"] < edge + width]
        if rows:
            bins.append(
                {
                    "from": edge,
                    "to": edge + width,
                    "instances": len(rows),
                    "mean_reduction_pct": statistics.mean(r["reduction_pct"] for r in rows),
                    "mean_fpr": statistics.mean(r["fpr"] for r in rows),
                }
            )
        edge += width
    return bins
