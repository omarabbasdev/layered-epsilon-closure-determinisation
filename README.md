# Layered epsilon-closure determinisation: implementation and measurements

Course project (Phase 2) for the paper

> M. S. Vural, "Language Bounds, Presentation Dependence, and Prefiltering Limits
> of Layered Epsilon-Closure Determinisation", *IEEE Access*, vol. 14,
> pp. 183475-183494, 2026. DOI: [10.1109/ACCESS.2026.3753568](https://doi.org/10.1109/ACCESS.2026.3753568)

The code was written from the definitions and equations of the paper. Nothing
from the author's Zenodo package (DOI 10.5281/zenodo.22117239) was downloaded,
read or copied, so every number below was produced by this repository alone.

## 1. The idea in one page

**Subset construction.** To turn a nondeterministic automaton into a
deterministic one, every DFA state is a set of NFA states. With epsilon
transitions the classical step is

```
Gamma_C(S, a) = E(move(S, a))                                      (3)
```

where `move(S, a)` collects the states reachable from `S` on the symbol `a`, and
`E(.)` adds every state reachable by epsilon transitions. An NFA with n states
can produce up to 2^n subsets, and epsilon edges make it worse, because the
closure enlarges every target.

**The relaxation.** The paper splits the classical step into layers and applies
the input symbol a second time to the states that the closure added:

```
A1 = move(S, a)                       the move layer
A2 = E(A1)                            the closure layer  (A1 + A2 = classical step)
Z  = A2 \ A1                          the states the closure added
A3 = move(E(Z), a)                    the re-application layer
Gamma_R(S, a) = A2 u A3               the layered transition                 (7)
```

No epsilon closure is applied to `A3`: those states enter the subset as they
are. The layered DFA `D_R` is built from `Gamma_R` exactly as the classical DFA
`D_C` is built from `Gamma_C`.

**Why it can be smaller.** Two subsets that differ before the extra members are
added can become equal afterwards, and fewer distinct subsets are then retained.
The price is that the automaton accepts words the source rejects: the epsilon
edge has become a junction where one symbol does the work of two.

**Why it never loses a match.** `A2` is a subset of `A2 u A3`, so every target
only grows. The DFA therefore accepts every word the source accepts (Lemma 1,
Corollary 2): false positives are possible, false negatives are not. That is the
soundness property a prefilter needs.

**What the paper proves, and this repository checks.**

| statement | content | checked here |
| --- | --- | --- |
| Lemma 1, Corollary 2 | `L(M)` is a subset of `L(D_R)`: no accepted word is lost | `tests/test_layered.py`, and `sound = True` on every instance of the experiment |
| Theorem 1 (sandwich) | `L(M)` within `L(D_R)` within `L(M1)` within `L(Mc)` within `L(Minf)` | `tests/test_theorems.py`, on random automata |
| Condition C | no state is the target of both an epsilon transition and a symbol transition | `automata.random_condition_c` builds automata that satisfy it |
| Theorem 2 | under condition C, `L(D_R) = L(M1)` exactly | `tests/test_layered.py`, on 40 automata |
| Proposition 5 | the two implementation shortcuts together lose words | `tests/test_variants.py`, with the paper's witness |
| Proposition 6 | with the abort shortcut the language depends on the state numbering | `tests/test_variants.py`, with the paper's witness |

## 2. What is in this repository

```
layered_dfa/
  automata.py    epsilon-NFA (states, delta, eps), move, E, E+, direct simulation,
                 the label-matrix generator, the Tabakov-Vardi generator,
                 random_condition_c, and state renumbering
  subset.py      the worklist determinisation, Gamma_C (3), Gamma_R (7),
                 layered_parts (A1, A2, Z, A3), the subset budget
  variants.py    Algorithm 1 of the paper with its two flags: single-step (12),
                 abort (13), both (14), neither (7)
  bounds.py      the shortcut automata M1 (10), Mc, Minf, and sc(q, a) (9)
  compare.py     exact language comparison by product construction, with a
                 shortest witness word
  counting.py    exact false-positive and false-negative counts by dynamic
                 programming over all words up to length k (equation 15)
  figure1.py     the paper's four-state example, with a step-by-step trace
  drawing.py     automaton drawing helper (Figure 1 reproduction)
  experiment.py  the headline experiment and its summary statistics
scripts/
  run_figure1.py     reproduces Figure 1 and prints the walkthrough
  run_experiment.py  runs the sample, writes the table, the chart and the summary
tests/               35 tests, standard library unittest only
results/             figure1.png, figure1.txt, results.csv, summary.json,
                     summary.md, chart.png
```

## 3. How to run everything

```bash
pip install -r requirements.txt     # matplotlib, for the two figures only
./run_all.sh                        # tests, then Figure 1, then the experiment
```

Individually:

```bash
python3 -m unittest discover -s tests -t . -v   # the test suite, about 1 second
python3 scripts/run_figure1.py                  # results/figure1.png, figure1.txt
python3 scripts/run_experiment.py               # results.csv, summary.md, chart.png
python3 scripts/run_experiment.py --quick       # a 4-instance smoke run
python3 scripts/run_experiment.py --model tabakov-vardi
```

Python 3.9 or newer. The automata code and the tests need no third-party
package; only `drawing.py` and the chart in `run_experiment.py` import
matplotlib.

## 4. Figure 1, reproduced

`python3 scripts/run_figure1.py` prints the walkthrough and writes
`results/figure1.png`:

```
initial subset E({k1}) = {k1}
classical: A1 = move(S, a) = {k2}
classical: A2 = E(A1) = {k2, k3}   -> subset {k2, k3}, rejecting: the word a is rejected
layered:   Z = A2 minus A1 = {k3}   (added by the closure)
layered:   A3 = move(E(Z), a) = {k4}   (the symbol applied a second time)
layered:   target = A2 u A3 = {k2, k3, k4}, accepting: the word a is accepted
```

The source automaton accepts only `aa`. The classical DFA rejects `a`, the
layered DFA accepts `a` and `aa` and rejects `aaa`. Both automata keep four
subsets here, so the example shows the mechanism, not a saving.

## 5. The headline experiment

Sample: 336 random epsilon-NFAs from the label-matrix generator, 7 sizes (8 to
20 states), 2 alphabets (2 and 3 symbols), 4 epsilon densities (0.3, 0.5, 0.7,
0.9 expected epsilon successors per state), 6 draws per grid point, fixed seeds.
Both constructions run with a budget of 4,000 subsets and are rerun with 100,000
when they exceed it. The false-positive rate is counted exactly for every
instance, over all words of length at most 12.

| measure | value |
| --- | --- |
| instances | 336, none censored, none over the second budget |
| mean subsets saved | **15.78%** |
| median subsets saved | 14.29% |
| layered DFA smaller | 69.6% of instances (equal on 25.3%) |
| mean exact false-positive rate, words up to 12 | **7.48%** |
| median exact false-positive rate | 0.71% |
| false negatives | **0 on every instance** |
| Pearson correlation, saving against rate | 0.28 |
| mean time ratio, layered / classical | 1.21 |

The saving grows with the number of states, as in the paper:

| states | classical subsets | layered subsets | mean saving | mean FPR |
| --- | --- | --- | --- | --- |
| 8 | 11.0 | 10.0 | 6.2% | 5.0% |
| 10 | 18.1 | 15.9 | 12.9% | 9.9% |
| 12 | 21.6 | 18.6 | 13.7% | 5.5% |
| 14 | 31.3 | 25.4 | 17.6% | 8.7% |
| 16 | 41.4 | 34.5 | 17.9% | 5.8% |
| 18 | 45.7 | 34.5 | 21.5% | 10.5% |
| 20 | 52.0 | 39.4 | 20.6% | 6.6% |

The rate rises with the saving inside every size class (Figure 1b of the chart):
the construction buys space with precision. `results/summary.md` holds the same
numbers, `results/results.csv` one row per automaton, `results/chart.png` the
three panels.

## 6. What matched the paper, and what did not

Matched:

* the direction of the error: no false negative on any of the 336 instances, and
  the product construction found no lost word in any test;
* the size of the saving on random automata: the paper reports 20.5% overall
  (6.3% at 10 states, 33.6% at 30), this sample 15.8% (6.2% at 8 states, 20.6%
  at 20 states). My automata are smaller than the paper's largest, so the
  growth has less room;
* the growth of the saving with the number of states, and the positive
  association between saving and false-positive rate;
* the constant-factor cost: the layered transition needs a second move and a
  second closure, and the mean time ratio is 1.21 here against 2.44 in the paper
  (different machine, unoptimised code in both cases, so only the direction is
  comparable);
* the theoretical statements that the tests reproduce: soundness, the sandwich,
  exactness under condition C, and the two counterexamples of Propositions 5
  and 6.

Not matched, or not reproduced:

* **the false-positive rate is lower here** (7.5% against the paper's 11% to
  16%). The rate depends on how many words of length at most 12 the source
  rejects and on how dense the automata are, so the two samples are not
  comparable number for number. The median is small in both (0.7% here);
* **the generator is denser than the paper's default.** In the paper's
  label-matrix model a state has a symbol successor with probability 0.8. On 8
  to 20 states that gives DFAs of only 2 to 6 states here, where there is almost
  nothing to merge, so this sample uses 2.4 expected symbol successors per state
  to reach the regime the paper studies (their DFA to NFA ratio is about 3.6).
  The parameter is `symbol_density` in `run_experiment.py`;
* **not reproduced**: the paper's 2,500-automaton study, minimisation
  (Moore/Hopcroft), the six competing reduction methods, the two independent
  library checks (`automata-lib`, `pyformlang`), the compiled regular-expression
  corpora, the depth-truncation comparison and the hard-negative sampling.
  Those need the rule sets, the libraries and hours of CPU, and they are not
  needed to demonstrate the construction. The paper's own numbers are quoted
  above instead;
* **the author's implementation depends on the state numbering** (Proposition
  6). This repository reproduces that as a test, and the production code never
  uses the abort, so the layered construction here is a function of the
  automaton.

## 7. Design notes

* `Gamma_R` is implemented twice: as set algebra (`subset.layered_step`) and as
  the traversal of Algorithm 1 (`variants.algorithm1_transition` with both flags
  false). The tests check that the two agree, which is the cheapest way to catch
  an off-by-one in the closure.
* Budgets raise `BudgetExceeded` instead of silently stopping, so an instance is
  never dropped without being recorded.
* The exact counter works on the product of the two DFAs, so the cost is the
  number of reachable product states, not `|T|^k` words.
* Seeding is a deterministic function of the grid point, so a single row of
  `results.csv` can be reproduced on its own from its `seed` column.

## 8. Reference

M. S. Vural, "Language Bounds, Presentation Dependence, and Prefiltering Limits
of Layered Epsilon-Closure Determinisation," *IEEE Access*, vol. 14,
pp. 183475-183494, 2026, doi: 10.1109/ACCESS.2026.3753568. Code and data:
doi 10.5281/zenodo.22117239 (not used here).
