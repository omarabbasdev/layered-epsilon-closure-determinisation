"""Tests for the epsilon-NFA representation and the random generators."""

import itertools
import random
import unittest

from layered_dfa.automata import EPSILON, ENFA, random_label_matrix, random_tabakov_vardi
from layered_dfa.subset import classical_dfa


def words(alphabet, max_len):
    for length in range(max_len + 1):
        for word in itertools.product(alphabet, repeat=length):
            yield word


class TestClosure(unittest.TestCase):
    def setUp(self):
        # 0 -eps-> 1 -eps-> 2, 2 -a-> 3
        self.nfa = ENFA(
            num_states=4,
            alphabet=("a",),
            delta={(2, "a"): [3]},
            eps={0: [1], 1: [2]},
            initial=0,
            finals={3},
        )

    def test_closure_is_extensive_and_idempotent(self):
        once = self.nfa.closure({0})
        self.assertEqual(once, frozenset({0, 1, 2}))
        self.assertEqual(self.nfa.closure(once), once)

    def test_closure_plus_needs_one_step(self):
        self.assertEqual(self.nfa.closure_plus({0}), frozenset({1, 2}))
        self.assertEqual(self.nfa.closure_plus({2}), frozenset())
        self.assertEqual(self.nfa.closure_plus({1}), frozenset({2}))

    def test_move_and_language(self):
        self.assertEqual(self.nfa.move({0}, "a"), frozenset())
        self.assertEqual(self.nfa.move({2}, "a"), frozenset({3}))
        self.assertTrue(self.nfa.accepts(("a",)))
        self.assertFalse(self.nfa.accepts(()))
        self.assertFalse(self.nfa.accepts(("a", "a")))


class TestAgainstSubsetConstruction(unittest.TestCase):
    """Direct simulation and subset construction must agree on every short word."""

    def test_simulation_matches_classical_dfa(self):
        for seed in range(25):
            rng = random.Random(seed)
            nfa = random_label_matrix(rng, 5, ("a", "b"), eps_density=0.8)
            dfa = classical_dfa(nfa)
            for word in words(("a", "b"), 4):
                self.assertEqual(
                    nfa.accepts(word),
                    dfa.accepts_word(word),
                    "seed %d, word %s" % (seed, word),
                )

    def test_renumbering_preserves_the_language(self):
        for seed in range(10):
            rng = random.Random(100 + seed)
            nfa = random_label_matrix(rng, 6, ("a", "b"), eps_density=0.6)
            order = list(range(6))
            rng.shuffle(order)
            renamed = nfa.copy_with_numbering(order)
            for word in words(("a", "b"), 4):
                self.assertEqual(nfa.accepts(word), renamed.accepts(word))


class TestGenerators(unittest.TestCase):
    def test_label_matrix_shape(self):
        nfa = random_label_matrix(random.Random(3), 10, ("a", "b"), eps_density=0.6)
        self.assertEqual(nfa.num_states, 10)
        self.assertTrue(nfa.finals)
        self.assertNotIn(EPSILON, nfa.alphabet)
        # every ordered pair of states carries at most one label
        for q in range(10):
            for target in range(10):
                if q == target:
                    continue
                labels = sum(1 for a in nfa.alphabet if target in nfa.delta.get((q, a), ()))
                labels += 1 if target in nfa.eps.get(q, ()) else 0
                self.assertLessEqual(labels, 1)

    def test_tabakov_vardi_shape(self):
        nfa = random_tabakov_vardi(random.Random(4), 12, ("a", "b", "c"), eps_density=0.6)
        self.assertEqual(nfa.num_states, 12)
        for a in nfa.alphabet:
            edges = sum(len(nfa.delta.get((q, a), ())) for q in range(12))
            self.assertEqual(edges, int(round(1.2 * 12)))

    def test_edges_iterator(self):
        nfa = random_label_matrix(random.Random(5), 5, ("a",), eps_density=0.6)
        counted = list(nfa.edges())
        expected = sum(len(v) for v in nfa.delta.values()) + sum(len(v) for v in nfa.eps.values())
        self.assertEqual(len(counted), expected)


if __name__ == "__main__":
    unittest.main()
