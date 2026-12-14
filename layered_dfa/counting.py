"""Exact false-positive and false-negative counts over all short words.

The rate of the paper is

    FPR_l = |{w : |w| <= l, w in L(D_R) \\ L(M)}| / |{w : |w| <= l, w not in L(M)}|
                                                                             (15)

and FNR_l is the same with the roles exchanged.  Both are counted exactly, with
no sampling, by dynamic programming over the product of the two automata: a
word of length n+1 extends a word of length n, so carrying, for every product
state, the number of words that reach it gives the exact counts at every length
in one pass.  The number of words grows exponentially (|T|^l), which is why the
paper uses dynamic programming instead of enumeration.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Optional, Tuple

from .subset import DFA


def _step(dfa: DFA, state: int, symbol: str) -> int:
    if state is None:
        return None
    return dfa.trans.get((state, symbol))


def exact_counts(
    exact: DFA, approximate: DFA, max_len: int
) -> Dict[str, object]:
    """Exact counts over all words of length at most ``max_len``.

    ``exact`` plays the role of M (the classical subset construction) and
    ``approximate`` the role of D_R (the layered construction).

    Returns a dictionary with

        false_positives  words accepted by ``approximate`` and rejected by ``exact``
        false_negatives  words accepted by ``exact`` and rejected by ``approximate``
        rejected_by_exact  the denominator of (15)
        accepted_by_exact  |L(M)| up to the bound
        total_words      |T|^0 + ... + |T|^max_len
        fpr, fnr         the rates, or None when the denominator is zero
        per_length       a list of dicts, one per length, with the same counts
    """
    if exact.alphabet != approximate.alphabet:
        raise ValueError("the two automata use different alphabets")
    start = (exact.initial, approximate.initial)
    current: Dict[Tuple[int, int], int] = {start: 1}
    fp = fn = rejected = accepted = 0
    total = 0
    per_length: List[Dict[str, int]] = []
    for length in range(max_len + 1):
        step_fp = step_fn = step_rej = step_acc = 0
        for (p, q), count in current.items():
            exact_accepts = p is not None and p in exact.finals
            approx_accepts = q is not None and q in approximate.finals
            if exact_accepts:
                step_acc += count
            else:
                step_rej += count
            if approx_accepts and not exact_accepts:
                step_fp += count
            if exact_accepts and not approx_accepts:
                step_fn += count
        per_length.append(
            {
                "length": length,
                "words": sum(current.values()),
                "false_positives": step_fp,
                "false_negatives": step_fn,
                "rejected_by_exact": step_rej,
                "accepted_by_exact": step_acc,
            }
        )
        fp += step_fp
        fn += step_fn
        rejected += step_rej
        accepted += step_acc
        total += sum(current.values())
        if length == max_len:
            break
        following: Dict[Tuple[int, int], int] = defaultdict(int)
        for (p, q), count in current.items():
            for symbol in exact.alphabet:
                following[(_step(exact, p, symbol), _step(approximate, q, symbol))] += count
        current = dict(following)
    return {
        "false_positives": fp,
        "false_negatives": fn,
        "rejected_by_exact": rejected,
        "accepted_by_exact": accepted,
        "total_words": total,
        "fpr": (fp / rejected) if rejected else None,
        "fnr": (fn / accepted) if accepted else None,
        "per_length": per_length,
    }


def brute_force_counts(exact: DFA, approximate: DFA, max_len: int) -> Dict[str, int]:
    """Enumerate every word up to ``max_len``.  Used by the tests only."""
    from itertools import product as cartesian

    fp = fn = rejected = accepted = 0
    for length in range(max_len + 1):
        for word in cartesian(exact.alphabet, repeat=length):
            in_exact = exact.accepts_word(word)
            in_approx = approximate.accepts_word(word)
            if in_exact:
                accepted += 1
                if not in_approx:
                    fn += 1
            else:
                rejected += 1
                if in_approx:
                    fp += 1
    return {
        "false_positives": fp,
        "false_negatives": fn,
        "rejected_by_exact": rejected,
        "accepted_by_exact": accepted,
    }


def count_accepted(dfa: DFA, max_len: int) -> List[int]:
    """Number of accepted words of each length 0..max_len (exact)."""
    current: Dict[Optional[int], int] = {dfa.initial: 1}
    out: List[int] = []
    for length in range(max_len + 1):
        out.append(sum(c for s, c in current.items() if s is not None and s in dfa.finals))
        if length == max_len:
            break
        following: Dict[Optional[int], int] = defaultdict(int)
        for state, count in current.items():
            for symbol in dfa.alphabet:
                following[_step(dfa, state, symbol)] += count
        current = dict(following)
    return out
