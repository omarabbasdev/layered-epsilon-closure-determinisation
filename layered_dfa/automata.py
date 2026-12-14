"""epsilon-NFA representation and the two random generators used in the paper.

An epsilon-NFA is the five-tuple M = (K, T, delta, k1, F) of the paper, with
transition relation

    delta : K x (T u {eps}) -> 2^K                                   (1)

States are the integers 0 .. n-1, the initial state is 0, and the alphabet is a
tuple of single-character symbols.  Symbol transitions live in ``delta``, keyed
by ``(state, symbol)``; epsilon transitions live in ``eps``, keyed by ``state``.
The two maps are kept apart so that ``move`` and the closure stay separate
operations, as in the paper.
"""

from __future__ import annotations

import random
from typing import Dict, FrozenSet, Iterable, Iterator, List, Sequence, Tuple

EPSILON = "eps"  # sentinel label used by the generators, never a real symbol


class ENFA:
    """A nondeterministic finite automaton with epsilon transitions."""

    def __init__(
        self,
        num_states: int,
        alphabet: Sequence[str],
        delta: Dict[Tuple[int, str], Iterable[int]],
        eps: Dict[int, Iterable[int]],
        initial: int = 0,
        finals: Iterable[int] = (),
    ) -> None:
        if num_states <= 0:
            raise ValueError("an automaton needs at least one state")
        if initial < 0 or initial >= num_states:
            raise ValueError("initial state out of range")
        self.num_states = num_states
        self.alphabet: Tuple[str, ...] = tuple(alphabet)
        # frozen copies: the transition relation never changes after construction
        self.delta: Dict[Tuple[int, str], FrozenSet[int]] = {
            (q, a): frozenset(t) for (q, a), t in delta.items() if t
        }
        self.eps: Dict[int, FrozenSet[int]] = {q: frozenset(t) for q, t in eps.items() if t}
        self.initial = initial
        self.finals: FrozenSet[int] = frozenset(finals)

    # ------------------------------------------------------------------ basic
    def move(self, states: Iterable[int], symbol: str) -> FrozenSet[int]:
        """move(S, a) = union of delta(q, a) over q in S            (2)"""
        out = set()
        for q in states:
            target = self.delta.get((q, symbol))
            if target:
                out |= target
        return frozenset(out)

    def closure(self, states: Iterable[int]) -> FrozenSet[int]:
        """E(S): the least set containing S and closed under eps-transitions."""
        seen = set(states)
        stack = list(seen)
        while stack:
            q = stack.pop()
            for t in self.eps.get(q, ()):
                if t not in seen:
                    seen.add(t)
                    stack.append(t)
        return frozenset(seen)

    def closure_plus(self, states: Iterable[int]) -> FrozenSet[int]:
        """E+(X): states reachable from X by at least one epsilon step  (8)."""
        first = set()
        for q in states:
            first |= self.eps.get(q, set())
        return self.closure(first)

    def accepting_states(self) -> FrozenSet[int]:
        return self.finals

    def accepts(self, word: Iterable[str]) -> bool:
        """Direct simulation: is the word in L(M)?"""
        current = self.closure({self.initial})
        for symbol in word:
            if symbol not in self.alphabet:
                raise ValueError("symbol %r not in the alphabet" % (symbol,))
            current = self.closure(self.move(current, symbol))
        return bool(current & self.finals)

    def edges(self) -> Iterator[Tuple[int, int, str]]:
        """Yield (source, target, label) for every transition, epsilon included."""
        for (q, a), targets in sorted(self.delta.items()):
            for t in sorted(targets):
                yield q, t, a
        for q, targets in sorted(self.eps.items()):
            for t in sorted(targets):
                yield q, t, EPSILON

    def copy_with_numbering(self, order: Sequence[int]) -> "ENFA":
        """Return the same automaton with the states renamed by ``order``.

        ``order[i]`` is the new number of old state ``i``.  Used to show that a
        construction that depends on the numbering (Section IV-E) really does
        give a different language for a different numbering.
        """
        if sorted(order) != list(range(self.num_states)):
            raise ValueError("order must be a permutation of the states")
        new_of = list(order)
        delta = {}
        for (q, a), targets in self.delta.items():
            delta[(new_of[q], a)] = [new_of[t] for t in targets]
        eps = {new_of[q]: [new_of[t] for t in targets] for q, targets in self.eps.items()}
        return ENFA(
            self.num_states,
            self.alphabet,
            delta,
            eps,
            initial=new_of[self.initial],
            finals=[new_of[f] for f in self.finals],
        )

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return "ENFA(%d states, %d symbols, %d eps edges, %d final)" % (
            self.num_states,
            len(self.alphabet),
            sum(len(v) for v in self.eps.values()),
            len(self.finals),
        )


# --------------------------------------------------------------- generators
def random_label_matrix(
    rng: random.Random,
    num_states: int,
    alphabet: Sequence[str],
    symbol_density: float = 0.8,
    eps_density: float = 0.6,
) -> ENFA:
    """Random automaton in the label-matrix style of Section V-A-2.

    Every ordered pair of distinct states (i, j) carries at most one label:
    nothing, a symbol, or epsilon.  ``eps_density`` is the expected number of
    epsilon successors per state, ``symbol_density`` the expected number of
    symbol successors per state (spread over the alphabet).  Nondeterminism
    therefore comes mostly from epsilon transitions, as in the paper.

    This is an independent implementation of the model described in the paper,
    not a copy of the author's generator.
    """
    if num_states < 2:
        raise ValueError("need at least two states")
    per_pair = 1.0 / (num_states - 1)
    p_eps = min(1.0, eps_density * per_pair)
    p_sym = min(1.0 - p_eps, symbol_density * per_pair)
    delta: Dict[Tuple[int, str], List[int]] = {}
    eps: Dict[int, List[int]] = {}
    for i in range(num_states):
        for j in range(num_states):
            if i == j:
                continue
            draw = rng.random()
            if draw < p_eps:
                eps.setdefault(i, []).append(j)
            elif draw < p_eps + p_sym:
                symbol = rng.choice(alphabet)
                delta.setdefault((i, symbol), []).append(j)
    max_final = num_states // 10 + 1
    how_many = rng.randint(1, max_final)
    candidates = [q for q in range(num_states)]
    finals = rng.sample(candidates, min(how_many, len(candidates)))
    return ENFA(num_states, alphabet, delta, eps, initial=0, finals=finals)


def random_tabakov_vardi(
    rng: random.Random,
    num_states: int,
    alphabet: Sequence[str],
    transition_density: float = 1.2,
    eps_density: float = 0.6,
    accept_density: float = 0.5,
) -> ENFA:
    """Random automaton in the style of Tabakov-Vardi (Section V-A-3).

    For every symbol exactly ``int(transition_density * num_states)`` distinct
    ordered pairs of distinct states are drawn without repetition, and exactly
    ``int(eps_density * num_states)`` epsilon edges are added.  States may
    therefore carry several successors under one symbol.
    """
    pairs = [(i, j) for i in range(num_states) for j in range(num_states) if i != j]
    delta: Dict[Tuple[int, str], List[int]] = {}
    for symbol in alphabet:
        how_many = min(len(pairs), max(1, int(round(transition_density * num_states))))
        for i, j in rng.sample(pairs, how_many):
            delta.setdefault((i, symbol), []).append(j)
    how_many_eps = min(len(pairs), max(0, int(round(eps_density * num_states))))
    eps: Dict[int, List[int]] = {}
    for i, j in rng.sample(pairs, how_many_eps):
        eps.setdefault(i, []).append(j)
    how_many_final = max(1, int(round(accept_density * num_states)))
    finals = rng.sample(range(num_states), min(how_many_final, num_states))
    return ENFA(num_states, alphabet, delta, eps, initial=0, finals=finals)


def random_condition_c(
    rng: random.Random,
    num_states: int,
    alphabet: Sequence[str],
    symbol_density: float = 0.8,
    eps_density: float = 0.6,
) -> ENFA:
    """Random automaton that satisfies condition C by construction.

    Condition C says that no state is the target of both an epsilon transition
    and a symbol transition.  Each state is therefore given a role: it may be a
    symbol target or an epsilon target, never both.  Used by the tests of
    Theorem 2, and useful in the code discussion as a way to build examples that
    are guaranteed to sit in the exact case.
    """
    roles = [rng.choice(("symbol", "epsilon")) for _ in range(num_states)]
    per_pair = 1.0 / (num_states - 1)
    delta: Dict[Tuple[int, str], List[int]] = {}
    eps: Dict[int, List[int]] = {}
    for i in range(num_states):
        for j in range(num_states):
            if i == j:
                continue
            if roles[j] == "symbol" and rng.random() < symbol_density * per_pair:
                delta.setdefault((i, rng.choice(alphabet)), []).append(j)
            elif roles[j] == "epsilon" and rng.random() < eps_density * per_pair:
                eps.setdefault(i, []).append(j)
    how_many = rng.randint(1, num_states // 10 + 1)
    finals = rng.sample(range(num_states), how_many)
    return ENFA(num_states, alphabet, delta, eps, initial=0, finals=finals)
