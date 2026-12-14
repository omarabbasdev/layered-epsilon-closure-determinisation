"""Classical subset construction and the layered construction of equation (7).

Both constructions are the same worklist algorithm; only the transition step
differs, so the comparison of Section V-D (retained subsets, cost per
transition) is a fair one: same code path, same order of exploration.
"""

from __future__ import annotations

from collections import deque
from typing import Callable, Dict, FrozenSet, Iterable, List, Optional, Set, Tuple

from .automata import ENFA

Subset = FrozenSet[int]
Transition = Callable[[Subset, str], Subset]


class BudgetExceeded(RuntimeError):
    """Raised when a construction keeps more subsets than the budget allows.

    The paper censors nothing: instances that exceed the first budget of 4,000
    are rerun with 100,000.  We do the same, and record the instance instead of
    dropping it.
    """


class DFA:
    """A deterministic automaton whose states are the retained subsets.

    ``states[i]`` is the subset that DFA state i stands for, ``trans`` maps
    (state index, symbol) to a state index, ``finals`` holds accepting indices.
    """

    def __init__(
        self,
        states: List[Subset],
        alphabet: Tuple[str, ...],
        trans: Dict[Tuple[int, str], int],
        initial: int,
        finals: Iterable[int],
        label: str = "",
    ) -> None:
        self.states = states
        self.alphabet = alphabet
        self.trans = trans
        self.initial = initial
        self.finals: Set[int] = set(finals)
        self.label = label

    @property
    def num_states(self) -> int:
        return len(self.states)

    def step(self, state: int, symbol: str) -> Optional[int]:
        """Target state, or None when the automaton is incomplete there."""
        return self.trans.get((state, symbol))

    def accepts_word(self, word: Iterable[str]) -> bool:
        current = self.initial
        for symbol in word:
            current = self.trans.get((current, symbol))
            if current is None:
                return False
        return current in self.finals

    def accepts_state(self, state: int) -> bool:
        return state in self.finals

    def sizes(self) -> Tuple[int, int]:
        """(number of retained subsets, total size of those subsets)."""
        return len(self.states), sum(len(s) for s in self.states)

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return "DFA(%s, %d states)" % (self.label or "unnamed", len(self.states))


def build_dfa(
    nfa: ENFA,
    transition: Transition,
    budget: Optional[int] = None,
    label: str = "",
) -> DFA:
    """Determinise ``nfa`` with an arbitrary transition function.

    The initial subset is E({k1}), which both constructions share, and a subset
    is accepting when it meets F.  With ``budget`` set, BudgetExceeded is
    raised as soon as the number of retained subsets would pass it.
    """
    start = nfa.closure({nfa.initial})
    order: List[Subset] = [start]
    index: Dict[Subset, int] = {start: 0}
    trans: Dict[Tuple[int, str], int] = {}
    finals: Set[int] = set()
    if start & nfa.finals:
        finals.add(0)
    queue = deque([0])
    while queue:
        i = queue.popleft()
        current = order[i]
        for symbol in nfa.alphabet:
            target = transition(current, symbol)
            j = index.get(target)
            if j is None:
                if budget is not None and len(order) >= budget:
                    raise BudgetExceeded(
                        "%s exceeded a budget of %d subsets" % (label or "construction", budget)
                    )
                j = len(order)
                index[target] = j
                order.append(target)
                if target & nfa.finals:
                    finals.add(j)
                queue.append(j)
            trans[(i, symbol)] = j
    return DFA(order, nfa.alphabet, trans, 0, finals, label=label)


# --------------------------------------------------------------- transitions
def classical_step(nfa: ENFA) -> Transition:
    """Gamma_C(S, a) = E(move(S, a))                                     (3)"""

    def step(subset: Subset, symbol: str) -> Subset:
        return nfa.closure(nfa.move(subset, symbol))

    return step


def layered_parts(nfa: ENFA, subset: Subset, symbol: str) -> Dict[str, Subset]:
    """The four sets of the layered transition, for inspection and teaching.

        A1 = move(S, a)                     the move layer            (4)
        A2 = E(A1)                          the closure layer         (5)
        Z  = A2 \\ A1                       the states the closure added
        A3 = move(E(Z), a)                  the re-application layer  (6)

    ``E(Z)`` is used rather than ``Z`` because equation (6) closes Z first; in
    practice E(Z) = Z whenever every state of Z is already epsilon-closed,
    which is not always the case.
    """
    a1 = nfa.move(subset, symbol)
    a2 = nfa.closure(a1)
    z = frozenset(a2 - a1)
    a3 = nfa.move(nfa.closure(z), symbol)
    return {"A1": a1, "A2": a2, "Z": z, "A3": a3}


def layered_step(nfa: ENFA) -> Transition:
    """Gamma_R(S, a) = A2 u A3, with no closure applied to A3        (7)"""

    def step(subset: Subset, symbol: str) -> Subset:
        parts = layered_parts(nfa, subset, symbol)
        return frozenset(parts["A2"] | parts["A3"])

    return step


def classical_dfa(nfa: ENFA, budget: Optional[int] = None) -> DFA:
    return build_dfa(nfa, classical_step(nfa), budget=budget, label="classical")


def layered_dfa(nfa: ENFA, budget: Optional[int] = None) -> DFA:
    return build_dfa(nfa, layered_step(nfa), budget=budget, label="layered")
