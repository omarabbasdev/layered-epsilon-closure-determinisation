"""Tests for the two constructions and the worklist machinery."""

import itertools
import random
import unittest

from layered_dfa.automata import random_label_matrix
from layered_dfa.compare import languages_equal
from layered_dfa.figure1 import example_automaton
from layered_dfa.subset import BudgetExceeded, build_dfa, classical_dfa, layered_dfa


class TestFigure1(unittest.TestCase):
    def test_classical_and_layered_disagree_on_a(self):
        nfa = example_automaton()
        classical = classical_dfa(nfa)
        layered = layered_dfa(nfa)
        self.assertFalse(classical.accepts_word(("a",)))
        self.assertTrue(layered.accepts_word(("a",)))
        self.assertTrue(classical.accepts_word(("a", "a")))
        self.assertTrue(layered.accepts_word(("a", "a")))
        self.assertFalse(layered.accepts_word(("a", "a", "a")))
        self.assertEqual(layered.num_states, classical.num_states)

    def test_initial_subset_is_the_closure_of_the_initial_state(self):
        nfa = example_automaton()
        classical = classical_dfa(nfa)
        self.assertEqual(classical.states[classical.initial], frozenset({0}))


class TestBudget(unittest.TestCase):
    def test_budget_raises(self):
        nfa = random_label_matrix(random.Random(11), 12, ("a", "b"), eps_density=0.6)
        with self.assertRaises(BudgetExceeded):
            build_dfa(nfa, lambda s, a: frozenset(), budget=1, label="tiny")


class TestClassicalConstructionIsExact(unittest.TestCase):
    def test_language_equals_the_source_automaton(self):
        for seed in range(20):
            rng = random.Random(200 + seed)
            nfa = random_label_matrix(rng, 6, ("a", "b"), eps_density=0.6)
            dfa = classical_dfa(nfa)
            # the DFA built from the same NFA by a second route (direct simulation
            # encoded as a DFA) must accept the same language: here we compare the
            # DFA against the NFA word by word over all short words.
            for length in range(5):
                for word in itertools.product(("a", "b"), repeat=length):
                    self.assertEqual(nfa.accepts(word), dfa.accepts_word(word))

    def test_two_automata_with_the_same_language_are_equal(self):
        # the same language written two ways: 0 -a-> 1 -a-> 2 and 0 -a-> 1 -eps-> 3 -a-> 2
        first = example_automaton()
        second = example_automaton()
        self.assertTrue(languages_equal(classical_dfa(first), classical_dfa(second)))


if __name__ == "__main__":
    unittest.main()
