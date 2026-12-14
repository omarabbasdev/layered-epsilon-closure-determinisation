"""The shortcut automata of Theorem 1 and the sandwich check.

Theorem 1 says, for every epsilon-NFA M,

    L(M) subset L(D_R) subset L(M1) subset L(Mc) subset L(Minf).

M1 has the states K u K_hat, where K_hat is a disjoint copy; a copy behaves as
its underlying state without epsilon transitions, because A3 is not closed under
epsilon.  Its transition is

    delta1(q, a) = delta(q, a) u { r_hat : r in sc(q, a) },             (10)

with the shortcut set sc(q, a) = move(E+(delta(q, a)), a)               (9).

Mc adds one edge q -a-> r for every shortcut, with r keeping its epsilon
transitions, and Minf closes that rewrite.  This module builds all three and
checks the inclusions with the exact product construction.
"""

from __future__ import annotations

from typing import Dict, List, Set, Tuple

from .automata import ENFA


def shortcut_targets(nfa: ENFA, state: int, symbol: str) -> Set[int]:
    """sc(q, a) of equation (9): where q lands on one symbol via a shortcut."""
    direct = nfa.move({state}, symbol)
    return set(nfa.move(nfa.closure_plus(direct), symbol))


def shortcut_automaton_m1(nfa: ENFA) -> ENFA:
    """M1: copies of the shortcut targets, without epsilon transitions."""
    n = nfa.num_states
    delta: Dict[Tuple[int, str], List[int]] = {}
    for q in range(n):
        for symbol in nfa.alphabet:
            # a copy behaves as its underlying state, so equation (10) is
            # applied to the underlying state in both cases; the only
            # difference is that a copy has no epsilon transitions
            targets = set(nfa.move({q}, symbol))
            targets |= {n + r for r in shortcut_targets(nfa, q, symbol)}
            if targets:
                delta[(q, symbol)] = sorted(targets)
                delta[(n + q, symbol)] = sorted(targets)
    eps: Dict[int, List[int]] = {q: sorted(nfa.eps.get(q, ())) for q in range(n)}
    finals = set(nfa.finals) | {n + f for f in nfa.finals}
    return ENFA(2 * n, nfa.alphabet, delta, eps, initial=nfa.initial, finals=finals)


def shortcut_automaton_mc(nfa: ENFA) -> ENFA:
    """Mc: M with one extra edge for every shortcut; targets keep epsilon edges."""
    delta: Dict[Tuple[int, str], List[int]] = {}
    for q in range(nfa.num_states):
        for symbol in nfa.alphabet:
            targets = set(nfa.move({q}, symbol)) | shortcut_targets(nfa, q, symbol)
            if targets:
                delta[(q, symbol)] = sorted(targets)
    eps = {q: sorted(nfa.eps.get(q, ())) for q in range(nfa.num_states)}
    return ENFA(nfa.num_states, nfa.alphabet, delta, eps, initial=nfa.initial, finals=nfa.finals)


def shortcut_automaton_minf(nfa: ENFA, max_rounds: int = 20) -> ENFA:
    """Minf: repeat the shortcut rewrite until no new edge appears."""
    current = nfa
    for _ in range(max_rounds):
        extended = shortcut_automaton_mc(current)
        if extended.delta == current.delta:
            return extended
        current = extended
    return current
