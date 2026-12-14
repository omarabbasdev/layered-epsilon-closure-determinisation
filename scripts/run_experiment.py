"""Run the headline experiment and write the table, the chart and a summary.

    python3 scripts/run_experiment.py            # the reported sample
    python3 scripts/run_experiment.py --quick    # a small sample, for a check

Outputs in results/:
    results.csv     one row per random automaton
    summary.json    the aggregate numbers
    summary.md      the same numbers as a table
    chart.png       retained subsets by size, and false positives against saving
"""

from __future__ import annotations

import argparse
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from layered_dfa import experiment  # noqa: E402

RESULTS = os.path.join(os.path.dirname(HERE), "results")


def make_chart(records, summary, path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink = "#1B2733"
    accent = "#0E6F6B"
    warn = "#B23A48"
    paper = "#FBF9F4"

    usable = [r for r in records if r.get("reduction_pct") is not None]
    defined = [r for r in usable if r.get("fpr") is not None]
    sizes = sorted({r["n"] for r in usable})
    classical_mean = [statistics.mean(r["classical_states"] for r in usable if r["n"] == n) for n in sizes]
    layered_mean = [statistics.mean(r["layered_states"] for r in usable if r["n"] == n) for n in sizes]

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.6))
    fig.patch.set_facecolor(paper)
    for ax in axes:
        ax.set_facecolor(paper)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.tick_params(colors=ink, labelsize=9)

    # (a) retained subsets, classical against layered
    x = range(len(sizes))
    width = 0.38
    axes[0].bar([i - width / 2 for i in x], classical_mean, width, color=ink, label="classical")
    axes[0].bar([i + width / 2 for i in x], layered_mean, width, color=accent, label="layered")
    for i, n in enumerate(sizes):
        row = summary["by_size"][n]
        axes[0].annotate(
            "-%.1f%%" % row["mean_reduction_pct"],
            (i, max(classical_mean[i], layered_mean[i])),
            textcoords="offset points",
            xytext=(0, 4),
            ha="center",
            fontsize=8,
            color=warn,
        )
    axes[0].set_xticks(list(x))
    axes[0].set_xticklabels([str(n) for n in sizes])
    axes[0].set_xlabel("states in the random epsilon-NFA", color=ink)
    axes[0].set_ylabel("retained subsets (mean)", color=ink)
    axes[0].set_title("(a) subsets kept, classical vs layered", color=ink, fontsize=11)
    axes[0].legend(frameon=False, fontsize=9)

    # (b) false-positive rate against the saving
    xs = [r["reduction_pct"] for r in defined]
    ys = [r["fpr"] for r in defined]
    axes[1].scatter(xs, ys, s=14, color=ink, alpha=0.35, linewidths=0)
    bins = experiment.saving_bins(records, width=10.0)
    if bins:
        bx = [b["mean_reduction_pct"] for b in bins]
        by = [b["mean_fpr"] for b in bins]
        axes[1].plot(bx, by, "-o", color=warn, lw=1.8, ms=5, label="mean per 10-point bin")
        for index, b in enumerate(bins):
            offset = (0, 8) if index % 2 == 0 else (0, -13)
            axes[1].annotate(
                "n=%d" % b["instances"],
                (b["mean_reduction_pct"], b["mean_fpr"]),
                textcoords="offset points",
                xytext=offset,
                ha="center",
                fontsize=7,
                color=ink,
            )
    axes[1].set_xlabel("subsets saved (%)", color=ink)
    axes[1].set_ylabel("exact false-positive rate, words up to 12", color=ink)
    axes[1].set_title("(b) the price of the saving", color=ink, fontsize=11)
    axes[1].legend(frameon=False, fontsize=9)

    # (c) both measures against epsilon density
    densities = sorted({r["eps_density"] for r in usable})
    red = [summary["by_eps_density"][d]["mean_reduction_pct"] for d in densities]
    fpr = [
        summary["by_eps_density"][d]["mean_fpr"] if summary["by_eps_density"][d]["mean_fpr"] is not None else 0.0
        for d in densities
    ]
    axes[2].plot(densities, red, "-o", color=accent, lw=1.8, ms=5, label="subsets saved (%)")
    axes[2].plot(densities, [100 * f for f in fpr], "-s", color=warn, lw=1.8, ms=5,
                 label="false-positive rate (x100)")
    axes[2].set_xlabel("expected epsilon successors per state", color=ink)
    axes[2].set_title("(c) effect of epsilon density", color=ink, fontsize=11)
    axes[2].legend(
        frameon=False,
        fontsize=9,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.16),
        ncol=2,
    )

    fig.suptitle(
        "Layered epsilon-closure determinisation on %d random automata: %.1f%% fewer subsets, "
        "mean false-positive rate %.1f%%"
        % (
            summary["instances_measured"],
            summary["mean_reduction_pct"],
            100 * (summary["mean_fpr"] or 0.0),
        ),
        color=ink,
        fontsize=12,
        y=1.0,
    )
    fig.tight_layout()
    fig.savefig(path, dpi=200, facecolor=paper, bbox_inches="tight")
    plt.close(fig)


def write_markdown(summary, path):
    lines = ["# Headline experiment", ""]
    lines.append("Random epsilon-NFAs, label-matrix generator, my own sample.")
    lines.append("")
    lines.append("| measure | value |")
    lines.append("| --- | --- |")
    lines.append("| instances measured | %d |" % summary["instances_measured"])
    lines.append("| instances with a defined false-positive rate | %d |" % summary["instances_with_defined_fpr"])
    lines.append("| budget escalated from 4,000 to 100,000 | %d |" % summary["budget_escalated"])
    lines.append("| censored instances | %d |" % summary["censored"])
    lines.append("| sound on every instance (no false negative) | %s |" % summary["sound_on_all"])
    lines.append("| mean subsets saved | %.2f%% |" % summary["mean_reduction_pct"])
    lines.append("| median subsets saved | %.2f%% |" % summary["median_reduction_pct"])
    lines.append("| layered smaller on | %.1f%% of instances |" % summary["share_layered_smaller_pct"])
    lines.append("| equal size on | %.1f%% of instances |" % summary["share_equal_pct"])
    lines.append("| mean exact false-positive rate | %.4f |" % (summary["mean_fpr"] or 0.0))
    lines.append("| median exact false-positive rate | %.4f |" % (summary["median_fpr"] or 0.0))
    lines.append("| mean false-negative rate | %.4f |" % (summary["mean_fnr"] or 0.0))
    lines.append("| Pearson correlation, saving vs rate | %.3f |" % (summary["pearson_reduction_vs_fpr"] or 0.0))
    lines.append("| mean time ratio, layered / classical | %.2f |" % summary["mean_time_ratio"])
    lines.append("")
    lines.append("## By automaton size")
    lines.append("")
    lines.append("| states | instances | classical subsets | layered subsets | mean saving | mean FPR |")
    lines.append("| --- | --- | --- | --- | --- | --- |")
    for n in sorted(summary["by_size"], key=lambda v: int(v)):
        row = summary["by_size"][n]
        rate = row["mean_fpr"]
        lines.append(
            "| %s | %d | %.1f | %.1f | %.2f%% | %s |"
            % (
                n,
                row["instances"],
                row["mean_classical_states"],
                row["mean_layered_states"],
                row["mean_reduction_pct"],
                ("%.4f" % rate) if rate is not None else "n/a",
            )
        )
    lines.append("")
    lines.append("## By epsilon density")
    lines.append("")
    lines.append("| epsilon successors per state | instances | mean saving | mean FPR |")
    lines.append("| --- | --- | --- | --- |")
    for d in sorted(summary["by_eps_density"], key=lambda v: float(v)):
        row = summary["by_eps_density"][d]
        rate = row["mean_fpr"]
        lines.append(
            "| %s | %d | %.2f%% | %s |"
            % (d, row["instances"], row["mean_reduction_pct"], ("%.4f" % rate) if rate is not None else "n/a")
        )
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="a small sample for a smoke check")
    parser.add_argument("--model", default="label-matrix", choices=["label-matrix", "tabakov-vardi"])
    args = parser.parse_args()
    os.makedirs(RESULTS, exist_ok=True)
    if args.quick:
        records = experiment.run_experiment(sizes=(8, 12), eps_densities=(0.4, 0.8), reps=2, model=args.model)
    else:
        records = experiment.run_experiment(
            sizes=(8, 10, 12, 14, 16, 18, 20),
            alphabet_sizes=(2, 3),
            eps_densities=(0.3, 0.5, 0.7, 0.9),
            reps=6,
            model=args.model,
        )
    summary = experiment.summarise(records)
    experiment.write_csv(records, os.path.join(RESULTS, "results.csv"))
    experiment.write_json(summary, os.path.join(RESULTS, "summary.json"))
    write_markdown(summary, os.path.join(RESULTS, "summary.md"))
    make_chart(records, summary, os.path.join(RESULTS, "chart.png"))
    print("instances: %d, measured: %d" % (summary["instances"], summary["instances_measured"]))
    print("mean subsets saved: %.2f%%" % summary["mean_reduction_pct"])
    print("mean false-positive rate: %.4f" % (summary["mean_fpr"] or 0.0))
    print("sound on all instances: %s" % summary["sound_on_all"])
    print("written: results/results.csv, results/summary.json, results/summary.md, results/chart.png")


if __name__ == "__main__":
    main()
