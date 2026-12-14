"""The paper's Figure 1 example, built and walked through step by step.

The source automaton has four states and one symbol a:

    k1 -a-> k2,  k2 -eps-> k3,  k3 -a-> k4,     k1 initial, k4 accepting,

so L(M) = {aa}.  Classical subset construction sends {k1} to {k2, k3} on a,
which does not meet F, and the word a is rejected.  The layered construction
adds k4, because k3 was added by the closure and carries an a-transition, and a
is accepted: the epsilon edge has become a junction where one symbol does the
work of two.

The functions here return the three automata and a trace of the steps, so the
example can be printed in a terminal, drawn, or shown in the code discussion.
"""

from __future__ import annotations

from typing import Dict, List

from .automata import ENFA
from .subset import DFA, classical_dfa, layered_dfa, layered_parts

NAMES = {0: "k1", 1: "k2", 2: "k3", 3: "k4"}


def example_automaton() -> ENFA:
    """The four-state automaton of Figure 1(a)."""
    return ENFA(
        num_states=4,
        alphabet=("a",),
        delta={(0, "a"): [1], (2, "a"): [3]},
        eps={1: [2]},
        initial=0,
        finals={3},
    )


def pretty(subset) -> str:
    """Print a subset with the paper's state names."""
    if not subset:
        return "{}"
    return "{" + ", ".join(NAMES.get(q, str(q)) for q in sorted(subset)) + "}"


def build_both() -> Dict[str, object]:
    nfa = example_automaton()
    return {
        "nfa": nfa,
        "classical": classical_dfa(nfa),
        "layered": layered_dfa(nfa),
    }


def walkthrough() -> List[str]:
    """A line-by-line account of reading a from the initial subset."""
    nfa = example_automaton()
    lines: List[str] = []
    start = nfa.closure({nfa.initial})
    lines.append("initial subset E({k1}) = %s" % pretty(start))
    parts = layered_parts(nfa, start, "a")
    lines.append("classical: A1 = move(S, a) = %s" % pretty(parts["A1"]))
    lines.append("classical: A2 = E(A1) = %s   -> subset %s, %s" % (
        pretty(parts["A2"]),
        pretty(parts["A2"]),
        "accepting" if (parts["A2"] & nfa.finals) else "rejecting: the word a is rejected",
    ))
    lines.append("layered:   Z = A2 minus A1 = %s   (added by the closure)" % pretty(parts["Z"]))
    lines.append("layered:   A3 = move(E(Z), a) = %s   (the symbol applied a second time)" % pretty(parts["A3"]))
    target = parts["A2"] | parts["A3"]
    lines.append("layered:   target = A2 u A3 = %s, %s" % (
        pretty(target),
        "accepting: the word a is accepted" if (target & nfa.finals) else "rejecting",
    ))
    lines.append("the classical DFA rejects a; the layered DFA accepts a and aa")
    return lines


def report() -> Dict[str, object]:
    """Everything the command-line script prints, as one dictionary."""
    built = build_both()
    nfa = built["nfa"]
    classical = built["classical"]
    layered = built["layered"]
    return {
        "walkthrough": walkthrough(),
        "language_of_source": [w for w in ("", "a", "aa", "aaa") if nfa.accepts(w)],
        "classical_states": len(classical.states),
        "layered_states": len(layered.states),
        "classical_accepts_a": classical.accepts_word(("a",)),
        "layered_accepts_a": layered.accepts_word(("a",)),
        "classical_accepts_aa": classical.accepts_word(("a", "a")),
        "layered_accepts_aa": layered.accepts_word(("a", "a")),
        "classical_accepts_aaa": classical.accepts_word(("a", "a", "a")),
        "layered_accepts_aaa": layered.accepts_word(("a", "a", "a")),
        "classical_transitions": _transitions_as_text(classical),
        "layered_transitions": _transitions_as_text(layered),
    }


def _transitions_as_text(dfa: DFA) -> List[str]:
    out = []
    for i, subset in enumerate(dfa.states):
        mark = "*" if i in dfa.finals else " "
        for symbol in dfa.alphabet:
            target = dfa.trans.get((i, symbol))
            if target is None:
                continue
            out.append("%s%s -%s-> %s" % (mark, pretty(subset), symbol, pretty(dfa.states[target])))
    return out
