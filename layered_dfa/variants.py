"""The four settings of the two implementation shortcuts (Section IV-E).

Algorithm 1 of the paper computes one layered transition and carries two flags:

* ``single_step`` replaces the closure of (5) by a single epsilon step, giving
  Z^sigma of (11) and the transition of (12);
* ``abort`` stops the traversal of E(Z) at the first state that has an
  a-transition, giving the transition of (13).

With both flags the original implementation (14) is reproduced.  With neither,
Algorithm 1 computes (7), so the function below doubles as a second, independent
implementation of the layered transition, written as a traversal rather than as
set algebra.  The test suite checks that the two agree.
"""

from __future__ import annotations

from typing import FrozenSet, Optional, Set, Tuple

from .automata import ENFA

Subset = FrozenSet[int]


def algorithm1_transition(
    nfa: ENFA,
    subset: Subset,
    symbol: str,
    single_step: bool = False,
    abort: bool = False,
    return_trace: bool = False,
):
    """One transition of Algorithm 1, with its two flags.

    The abort flag is the only place where the numbering of the states affects
    the result: the traversal visits states in increasing order, so the first
    symbol-successor it meets depends on that order (Proposition 6).
    """
    # line 1: the move layer
    d1: Set[int] = set(nfa.move(subset, symbol))
    trace = {"D1": frozenset(d1)}
    if single_step:
        # lines 2-4: a single epsilon step, states of D1 kept
        z: Set[int] = set()
        for q in d1:
            z |= set(nfa.eps.get(q, ()))
        target: Set[int] = set(d1) | z
        trace["Z"] = frozenset(z)
    else:
        # lines 6-7: the full closure, then the difference
        target = set(nfa.closure(d1))
        z = target - d1
        trace["Z"] = frozenset(z)
    frontier = sorted(z)
    seen: Set[int] = set(z)
    while frontier:
        x = frontier.pop(0)                      # least element of the frontier
        symbol_targets = set(nfa.delta.get((x, symbol), ()))
        eps_targets = set(nfa.eps.get(x, ()))
        for y in sorted(symbol_targets | eps_targets):
            target.add(y)                        # line 14
            if abort and y in symbol_targets:
                trace["aborted_at"] = x
                trace["C"] = frozenset({y})
                result = frozenset(target)
                return (result, trace) if return_trace else result
            if y in eps_targets and y not in seen:
                seen.add(y)
                frontier.append(y)
                frontier.sort()
    trace["aborted_at"] = None
    result = frozenset(target)
    return (result, trace) if return_trace else result


def variant_step(nfa: ENFA, single_step: bool = False, abort: bool = False):
    """A transition function for build_dfa, with the given shortcut flags."""

    def step(subset: Subset, symbol: str) -> Subset:
        return algorithm1_transition(nfa, subset, symbol, single_step, abort)

    return step


# The three named variants of the paper, plus the full construction.
def sigma_step(nfa: ENFA):        # single-step shortcut only, (12)
    return variant_step(nfa, single_step=True, abort=False)


def beta_step(nfa: ENFA):         # abort only, (13)
    return variant_step(nfa, single_step=False, abort=True)


def sigma_beta_step(nfa: ENFA):   # the author's original implementation, (14)
    return variant_step(nfa, single_step=True, abort=True)


def full_step(nfa: ENFA):         # neither shortcut: (7)
    return variant_step(nfa, single_step=False, abort=False)
