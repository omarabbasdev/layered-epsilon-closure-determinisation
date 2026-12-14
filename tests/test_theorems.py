"""Theorem 1 (the sandwich) and the soundness guarantee, on random automata."""

import random
import unittest

from layered_dfa.automata import random_label_matrix
from layered_dfa.bounds import (
    shortcut_automaton_m1,
    shortcut_automaton_mc,
    shortcut_automaton_minf,
    shortcut_targets,
)
from layered_dfa.compare import difference_witness
from layered_dfa.subset import classical_dfa, layered_dfa


class TestSandwich(unittest.TestCase):
    def test_five_languages_are_nested(self):
        """L(M) within L(D_R) within L(M1) within L(Mc) within L(Minf)."""
        checked = 0
        for seed in range(25):
            rng = random.Random(3300 + seed)
            nfa = random_label_matrix(rng, 5, ("a", "b"), eps_density=0.6)
            source = classical_dfa(nfa)
            layered = layered_dfa(nfa)
            m1 = classical_dfa(shortcut_automaton_m1(nfa), budget=20000)
            mc = classical_dfa(shortcut_automaton_mc(nfa), budget=20000)
            minf = classical_dfa(shortcut_automaton_minf(nfa), budget=20000)
            self.assertIsNone(difference_witness(source, layered), "seed %d: source not inside D_R" % seed)
            self.assertIsNone(difference_witness(layered, m1), "seed %d: D_R not inside M1" % seed)
            self.assertIsNone(difference_witness(m1, mc), "seed %d: M1 not inside Mc" % seed)
            self.assertIsNone(difference_witness(mc, minf), "seed %d: Mc not inside Minf" % seed)
            checked += 1
        self.assertEqual(checked, 25)

    def test_shortcut_targets_are_exactly_the_two_step_targets(self):
        rng = random.Random(11)
        nfa = random_label_matrix(rng, 6, ("a",), eps_density=0.6)
        for q in range(6):
            expected = set()
            for t in nfa.move({q}, "a"):
                for n in nfa.closure_plus({t}):
                    expected |= set(nfa.move({n}, "a"))
            self.assertEqual(shortcut_targets(nfa, q, "a"), expected)


if __name__ == "__main__":
    unittest.main()
