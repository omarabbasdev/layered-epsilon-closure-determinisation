"""Exact language comparison by product construction (Section V-A-4).

Two DFAs are compared by a breadth-first search over the product of their state
sets.  A product state (p, q) pairs a state p of the first automaton with a
state q of the second.  Reaching a pair where one accepts and the other does
not proves that the languages differ, and the path to that pair is a shortest
witness word.  Exhausting the product proves inclusion or equality.

Incomplete automata are handled with an explicit dead state, so the product is
always complete and the search is finite.
"""

from __future__ import annotations

from collections import deque
from typing import Dict, List, Optional, Sequence, Tuple

from .subset import DFA

DEAD = -1  # a state that is never accepting and loops to itself


def _step(dfa: DFA, state: int, symbol: str) -> int:
    if state == DEAD:
        return DEAD
    target = dfa.trans.get((state, symbol))
    return DEAD if target is None else target


def _accepts(dfa: DFA, state: int) -> bool:
    return state != DEAD and state in dfa.finals


def difference_witness(first: DFA, second: DFA) -> Optional[Tuple[str, ...]]:
    """Shortest word in L(first) \\ L(second), or None if there is none."""
    if first.alphabet != second.alphabet:
        raise ValueError("the two automata use different alphabets")
    start = (first.initial, second.initial)
    queue = deque([start])
    parent: Dict[Tuple[int, int], Tuple[Optional[Tuple[int, int]], Optional[str]]] = {
        start: (None, None)
    }
    while queue:
        state = queue.popleft()
        p, q = state
        if _accepts(first, p) and not _accepts(second, q):
            word: List[str] = []
            cursor: Optional[Tuple[int, int]] = state
            while cursor is not None:
                previous, symbol = parent[cursor]
                if symbol is not None:
                    word.append(symbol)
                cursor = previous
            word.reverse()
            return tuple(word)
        for symbol in first.alphabet:
            nxt = (_step(first, p, symbol), _step(second, q, symbol))
            if nxt not in parent:
                parent[nxt] = (state, symbol)
                queue.append(nxt)
    return None


def is_subset(first: DFA, second: DFA) -> bool:
    """Is L(first) a subset of L(second)?"""
    return difference_witness(first, second) is None


def languages_equal(first: DFA, second: DFA) -> bool:
    """Is L(first) = L(second)?  Both directions are decided exactly."""
    return difference_witness(first, second) is None and difference_witness(second, first) is None


def compare(first: DFA, second: DFA) -> Dict[str, object]:
    """A small report: verdict plus a shortest witness for each direction."""
    forward = difference_witness(first, second)
    backward = difference_witness(second, first)
    return {
        "equal": forward is None and backward is None,
        "subset": forward is None,
        "witness_first_minus_second": forward,
        "witness_second_minus_first": backward,
    }


def product_size(first: DFA, second: DFA) -> int:
    """Number of reachable product states (a measure of the comparison's cost)."""
    start = (first.initial, second.initial)
    seen = {start}
    queue = deque([start])
    while queue:
        p, q = queue.popleft()
        for symbol in first.alphabet:
            nxt = (_step(first, p, symbol), _step(second, q, symbol))
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return len(seen)
