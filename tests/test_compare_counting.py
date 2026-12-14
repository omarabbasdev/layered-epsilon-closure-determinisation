"""Tests for exact language comparison and exact false-positive counting."""

import itertools
import random
import unittest

from layered_dfa.automata import random_label_matrix
from layered_dfa.compare import (
    difference_witness,
    is_subset,
    languages_equal,
    product_size,
)
from layered_dfa.counting import brute_force_counts, count_accepted, exact_counts
from layered_dfa.figure1 import example_automaton
from layered_dfa.subset import DFA, classical_dfa, layered_dfa


def build_dfa_from_edges(num_states, alphabet, edges, initial, finals):
    trans = {}
    for source, symbol, target in edges:
        trans[(source, symbol)] = target
    return DFA([frozenset({i}) for i in range(num_states)], alphabet, trans, initial, finals)


class TestComparison(unittest.TestCase):
    def test_witness_is_a_shortest_difference(self):
        aaa = build_dfa_from_edges(
            4, ("a",), [(0, "a", 1), (1, "a", 2), (2, "a", 3)], 0, {3}
        )  # L = {aaa}
        aa = build_dfa_from_edges(3, ("a",), [(0, "a", 1), (1, "a", 2)], 0, {2})  # L = {aa}
        self.assertEqual(difference_witness(aaa, aa), ("a", "a", "a"))
        self.assertEqual(difference_witness(aa, aaa), ("a", "a"))
        self.assertFalse(is_subset(aaa, aa))
        self.assertFalse(languages_equal(aaa, aa))

    def test_inclusion_and_equality(self):
        nfa = example_automaton()
        classical = classical_dfa(nfa)
        layered = layered_dfa(nfa)
        self.assertTrue(is_subset(classical, layered))
        self.assertFalse(is_subset(layered, classical))
        self.assertFalse(languages_equal(layered, classical))
        self.assertTrue(languages_equal(classical, classical))
        self.assertGreater(product_size(classical, layered), 0)


class TestCounting(unittest.TestCase):
    def test_dynamic_programming_matches_enumeration(self):
        for seed in range(12):
            rng = random.Random(4400 + seed)
            nfa = random_label_matrix(rng, 5, ("a", "b"), eps_density=0.6)
            exact = classical_dfa(nfa)
            approximate = layered_dfa(nfa)
            fast = exact_counts(exact, approximate, 5)
            slow = brute_force_counts(exact, approximate, 5)
            for key in ("false_positives", "false_negatives", "rejected_by_exact", "accepted_by_exact"):
                self.assertEqual(fast[key], slow[key], "seed %d, %s" % (seed, key))

    def test_no_false_negatives_on_random_automata(self):
        for seed in range(12):
            rng = random.Random(5500 + seed)
            nfa = random_label_matrix(rng, 6, ("a", "b"), eps_density=0.7)
            counts = exact_counts(classical_dfa(nfa), layered_dfa(nfa), 8)
            self.assertEqual(counts["false_negatives"], 0)

    def test_undefined_rate_when_nothing_is_rejected(self):
        # an automaton that accepts every word has no denominator in (15)
        everything = DFA(
            [frozenset({0})],
            ("a",),
            {(0, "a"): 0},
            0,
            {0},
        )
        counts = exact_counts(everything, everything, 3)
        self.assertIsNone(counts["fpr"])
        self.assertEqual(counts["rejected_by_exact"], 0)

    def test_count_accepted_matches_enumeration(self):
        rng = random.Random(77)
        nfa = random_label_matrix(rng, 4, ("a", "b"), eps_density=0.6)
        dfa = classical_dfa(nfa)
        fast = count_accepted(dfa, 5)
        slow = [
            sum(1 for w in itertools.product(("a", "b"), repeat=length) if dfa.accepts_word(w))
            for length in range(6)
        ]
        self.assertEqual(fast, slow)

    def test_total_words(self):
        rng = random.Random(78)
        nfa = random_label_matrix(rng, 4, ("a", "b"), eps_density=0.6)
        counts = exact_counts(classical_dfa(nfa), layered_dfa(nfa), 4)
        self.assertEqual(counts["total_words"], sum(2 ** n for n in range(5)))


if __name__ == "__main__":
    unittest.main()
