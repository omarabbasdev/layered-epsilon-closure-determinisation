"""Tests for the layered transition of equation (7)."""

import random
import unittest

from layered_dfa.automata import ENFA, random_condition_c, random_label_matrix
from layered_dfa.bounds import shortcut_automaton_m1
from layered_dfa.compare import difference_witness, languages_equal
from layered_dfa.figure1 import example_automaton
from layered_dfa.subset import classical_dfa, layered_dfa, layered_parts, layered_step
from layered_dfa.variants import algorithm1_transition


def satisfies_condition_c(nfa: ENFA) -> bool:
    eps_targets = set()
    for targets in nfa.eps.values():
        eps_targets |= set(targets)
    symbol_targets = set()
    for targets in nfa.delta.values():
        symbol_targets |= set(targets)
    return not (eps_targets & symbol_targets)


class TestLayers(unittest.TestCase):
    def test_three_layers_of_figure1(self):
        nfa = example_automaton()
        parts = layered_parts(nfa, frozenset({0}), "a")
        self.assertEqual(parts["A1"], frozenset({1}))
        self.assertEqual(parts["A2"], frozenset({1, 2}))
        self.assertEqual(parts["Z"], frozenset({2}))
        self.assertEqual(parts["A3"], frozenset({3}))

    def test_target_contains_the_classical_step(self):
        for seed in range(30):
            rng = random.Random(seed)
            nfa = random_label_matrix(rng, 6, ("a", "b"), eps_density=0.8)
            step = layered_step(nfa)
            for subset in ({0}, {1, 2}, frozenset(range(6))):
                for symbol in nfa.alphabet:
                    parts = layered_parts(nfa, frozenset(subset), symbol)
                    target = step(frozenset(subset), symbol)
                    self.assertTrue(parts["A1"] <= parts["A2"])
                    self.assertTrue(parts["A2"] <= target)
                    self.assertEqual(parts["Z"], parts["A2"] - parts["A1"])
                    self.assertEqual(target, parts["A2"] | parts["A3"])

    def test_traversal_and_set_algebra_agree(self):
        """Algorithm 1 with both flags false must compute equation (7)."""
        for seed in range(25):
            rng = random.Random(500 + seed)
            nfa = random_label_matrix(rng, 7, ("a", "b"), eps_density=0.7)
            step = layered_step(nfa)
            for subset in ({0}, {1, 3}, frozenset({2, 4}), frozenset(range(7))):
                for symbol in nfa.alphabet:
                    self.assertEqual(
                        step(frozenset(subset), symbol),
                        algorithm1_transition(nfa, frozenset(subset), symbol, False, False),
                    )


class TestSoundness(unittest.TestCase):
    def test_layered_never_rejects_an_accepted_word(self):
        """Corollary 2: L(M) is a subset of L(D_R)."""
        for seed in range(40):
            rng = random.Random(900 + seed)
            nfa = random_label_matrix(rng, 6, ("a", "b"), eps_density=0.6)
            exact = classical_dfa(nfa)
            layered = layered_dfa(nfa)
            self.assertIsNone(difference_witness(exact, layered), "seed %d lost a word" % seed)

    def test_strictness_on_figure1(self):
        nfa = example_automaton()
        self.assertFalse(languages_equal(classical_dfa(nfa), layered_dfa(nfa)))


class TestConditionC(unittest.TestCase):
    def test_generated_automata_satisfy_condition_c(self):
        for seed in range(10):
            nfa = random_condition_c(random.Random(seed), 8, ("a", "b"))
            self.assertTrue(satisfies_condition_c(nfa))

    def test_theorem_2_exactness_under_condition_c(self):
        """Under condition C, L(D_R) equals L(M1)."""
        checked = 0
        for seed in range(40):
            rng = random.Random(1300 + seed)
            nfa = random_condition_c(rng, 6, ("a", "b"), eps_density=0.8)
            layered = layered_dfa(nfa)
            m1 = classical_dfa(shortcut_automaton_m1(nfa), budget=20000)
            self.assertTrue(languages_equal(layered, m1), "seed %d" % seed)
            checked += 1
        self.assertGreaterEqual(checked, 30)


if __name__ == "__main__":
    unittest.main()
