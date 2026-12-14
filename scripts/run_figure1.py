"""Reproduce Figure 1 of the paper and print the walkthrough.

    python3 scripts/run_figure1.py

Writes results/figure1.png and results/figure1.txt.
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from layered_dfa import drawing, figure1  # noqa: E402

RESULTS = os.path.join(os.path.dirname(HERE), "results")


def main() -> None:
    os.makedirs(RESULTS, exist_ok=True)
    report = figure1.report()
    lines = []
    lines.append("Figure 1 of Vural (2026): the four-state example")
    lines.append("")
    lines.extend(report["walkthrough"])
    lines.append("")
    lines.append("words accepted by the source automaton: %s" % (report["language_of_source"],))
    lines.append("retained subsets: classical %d, layered %d" % (
        report["classical_states"], report["layered_states"]))
    lines.append("classical DFA accepts a / aa / aaa: %s / %s / %s" % (
        report["classical_accepts_a"], report["classical_accepts_aa"], report["classical_accepts_aaa"]))
    lines.append("layered DFA   accepts a / aa / aaa: %s / %s / %s" % (
        report["layered_accepts_a"], report["layered_accepts_aa"], report["layered_accepts_aaa"]))
    lines.append("")
    lines.append("classical transitions:")
    lines.extend("  " + line for line in report["classical_transitions"])
    lines.append("")
    lines.append("layered transitions:")
    lines.extend("  " + line for line in report["layered_transitions"])
    text = "\n".join(lines)
    print(text)
    with open(os.path.join(RESULTS, "figure1.txt"), "w", encoding="utf-8") as handle:
        handle.write(text + "\n")
    drawing.figure1(os.path.join(RESULTS, "figure1.png"))
    print("\nwritten: results/figure1.png, results/figure1.txt")


if __name__ == "__main__":
    main()
