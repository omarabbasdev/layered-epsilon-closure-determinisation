"""Tests for the implementation shortcuts of Section IV-E.

Two propositions are reproduced with the paper's own witnesses:

* Proposition 5: the two shortcuts together lose a word.
* Proposition 6: with the abort, the constructed language depends on the
  numbering of the states.
"""

import random
import unittest

from layered_dfa.automata import ENFA, random_label_matrix
from layered_dfa.compare import difference_witness
from layered_dfa.subset import build_dfa, classical_dfa
from layered_dfa.variants import beta_step, sigma_beta_step, sigma_step


def proposition5_witness() -> ENFA:
    """K = {k1, k2, k3}, F = {k3}, k1 -eps-> k2, k2 -a-> k1, k2 -eps-> k3."""
    return ENFA(
        num_states=3,
        alphabet=("a",),
        delta={(1, "a"): [0]},
        eps={0: [1], 1: [2]},
        initial=0,
        finals={2},
    )


def proposition6_witness() -> ENFA:
    """Three states over {a, b} with F = {0}:
    0-b->1, 0-eps->2, 1-eps->0, 1-b->2, 2-a->0, 2-b->1.
    """
    return ENFA(
        num_states=3,
        alphabet=("a", "b"),
        delta={(0, "b"): [1], (1, "b"): [2], (2, "a"): [0], (2, "b"): [1]},
        eps={0: [2], 1: [0]},
        initial=0,
        finals={0},
    )


class TestProposition5(unittest.TestCase):
    def test_the_two_shortcuts_together_lose_a_word(self):
        nfa = proposition5_witness()
        self.assertTrue(nfa.accepts(("a",)))
        exact = classical_dfa(nfa)
        original = build_dfa(nfa, sigma_beta_step(nfa), label="sigma+beta")
        self.assertTrue(exact.accepts_word(("a",)))
        self.assertFalse(original.accepts_word(("a",)))
        self.assertIsNotNone(difference_witness(exact, original))


class TestProposition6(unittest.TestCase):
    def test_the_abort_depends_on_the_numbering(self):
        nfa = proposition6_witness()
        other_numbering = nfa.copy_with_numbering([0, 2, 1])
        first = build_dfa(nfa, sigma_beta_step(nfa), label="first numbering")
        second = build_dfa(other_numbering, sigma_beta_step(other_numbering), label="second numbering")
        accepted_first = first.accepts_word(("b", "a"))
        accepted_second = second.accepts_word(("b", "a"))
        self.assertNotEqual(accepted_first, accepted_second)
        # the word is in the source language, so one of the two is losing it
        self.assertTrue(nfa.accepts(("b", "a")))


class TestEachShortcutAloneIsSound(unittest.TestCase):
    def test_sigma_and_beta_keep_the_language(self):
        """Proposition 4: each shortcut alone is sound."""
        for seed in range(20):
            rng = random.Random(2100 + seed)
            nfa = random_label_matrix(rng, 6, ("a", "b"), eps_density=0.6)
            exact = classical_dfa(nfa)
            for step in (sigma_step(nfa), beta_step(nfa)):
                variant = build_dfa(nfa, step, label="variant")
                self.assertIsNone(difference_witness(exact, variant), "seed %d" % seed)


if __name__ == "__main__":
    unittest.main()
