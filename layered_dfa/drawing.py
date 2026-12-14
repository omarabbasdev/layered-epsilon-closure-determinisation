"""A small automaton drawing helper, used for the Figure 1 reproduction.

Positions are given by the caller so that a drawing can be laid out by hand;
without positions the states are placed on a circle.  Nothing here is part of
the algorithm, it only makes the results visible.
"""

from __future__ import annotations

import math
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Arc, Circle, FancyArrowPatch  # noqa: E402

INK = "#1B2733"
ACCENT = "#0E6F6B"
WARN = "#B23A48"
PAPER = "#FBF9F4"


def circular_positions(count: int, radius: float = 1.0) -> Dict[int, Tuple[float, float]]:
    if count == 1:
        return {0: (0.0, 0.0)}
    return {
        i: (radius * math.cos(2 * math.pi * i / count), radius * math.sin(2 * math.pi * i / count))
        for i in range(count)
    }


def draw_automaton(
    ax,
    nodes: Sequence[str],
    edges: Iterable[Tuple[int, int, str]],
    initial: int,
    finals: Iterable[int],
    positions: Optional[Dict[int, Tuple[float, float]]] = None,
    title: str = "",
    node_radius: float = 0.22,
    highlight: Optional[Iterable[int]] = None,
) -> None:
    """Draw one automaton: circles, arrows and edge labels."""
    finals = set(finals)
    highlight = set(highlight or ())
    positions = positions or circular_positions(len(nodes))
    ax.set_aspect("equal")
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=11, color=INK, pad=6)

    # group parallel edges so that two labels on the same pair are printed once
    grouped: Dict[Tuple[int, int], List[str]] = {}
    for source, target, label in edges:
        grouped.setdefault((source, target), []).append(label)

    for (source, target), labels in grouped.items():
        label = ", ".join(sorted(labels))
        if source == target:  # self-loop drawn as an arc above the state
            x, y = positions[source]
            loop_radius = node_radius * 1.45
            ax.add_patch(
                Arc(
                    (x, y),
                    width=2 * loop_radius,
                    height=2 * loop_radius,
                    theta1=22,
                    theta2=158,
                    lw=1.2,
                    color=INK,
                )
            )
            ax.annotate(
                "",
                xy=(x + loop_radius * math.cos(math.radians(22)),
                    y + loop_radius * math.sin(math.radians(22))),
                xytext=(x + loop_radius * math.cos(math.radians(40)),
                        y + loop_radius * math.sin(math.radians(40))),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2, mutation_scale=10),
            )
            ax.text(x, y + loop_radius * 1.08, label, ha="center", va="bottom", fontsize=9, color=INK)
            continue
        start = positions[source]
        end = positions[target]
        patch = FancyArrowPatch(
            start,
            end,
            shrinkA=node_radius * 72,
            shrinkB=node_radius * 72,
            arrowstyle="-|>",
            mutation_scale=12,
            lw=1.3,
            color=INK,
            connectionstyle="arc3,rad=0.08",
        )
        ax.add_patch(patch)
        mx = (start[0] + end[0]) / 2
        my = (start[1] + end[1]) / 2
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        length = math.hypot(dx, dy) or 1.0
        ox, oy = -dy / length * 0.13, dx / length * 0.13
        ax.text(mx + ox, my + oy, label, ha="center", va="center", fontsize=9, color=INK,
                bbox=dict(boxstyle="round,pad=0.12", fc=PAPER, ec="none"))

    for i, name in enumerate(nodes):
        x, y = positions[i]
        face = "#DFF0EC" if i in highlight else "white"
        ax.add_patch(Circle((x, y), node_radius, facecolor=face, edgecolor=INK, lw=1.3, zorder=3))
        if i in finals:
            ax.add_patch(Circle((x, y), node_radius * 0.78, facecolor="none", edgecolor=INK, lw=1.0, zorder=3))
        size = 10 if len(name) <= 6 else (9 if len(name) <= 10 else 8)
        ax.text(x, y, name, ha="center", va="center", fontsize=size, color=INK, zorder=4)

    # the initial-state arrow
    x, y = positions[initial]
    ax.add_patch(
        FancyArrowPatch(
            (x - node_radius * 2.2, y + node_radius * 0.7),
            (x - node_radius * 1.02, y + node_radius * 0.1),
            arrowstyle="-|>",
            mutation_scale=12,
            lw=1.3,
            color=ACCENT,
        )
    )
    xs = [p[0] for p in positions.values()]
    ys = [p[1] for p in positions.values()]
    ax.set_xlim(min(xs) - 0.7, max(xs) + 0.7)
    ax.set_ylim(min(ys) - 0.7, max(ys) + 0.7)


def figure1(path: str) -> None:
    """Draw the three panels of Figure 1 from the constructed automata."""
    from .automata import EPSILON
    from .figure1 import build_both

    built = build_both()
    nfa = built["nfa"]
    classical = built["classical"]
    layered = built["layered"]

    fig, axes = plt.subplots(1, 3, figsize=(13.6, 4.6))
    fig.patch.set_facecolor(PAPER)
    for ax in axes:
        ax.set_facecolor(PAPER)

    positions_nfa = {0: (0.0, 0.0), 1: (1.15, 0.0), 2: (2.3, 0.0), 3: (3.45, 0.0)}
    draw_automaton(
        axes[0],
        ["k1", "k2", "k3", "k4"],
        [(s, t, ("eps" if label == EPSILON else label)) for s, t, label in nfa.edges()],
        nfa.initial,
        nfa.finals,
        positions=positions_nfa,
        title="(a) source automaton, L = {aa}",
    )

    def dfa_edges(dfa):
        names = {}
        for i, subset in enumerate(dfa.states):
            names[i] = "{" + ",".join("k%d" % (q + 1) for q in sorted(subset)) + "}"
        edges = []
        for (i, symbol), j in dfa.trans.items():
            edges.append((i, j, symbol))
        return [names[i] for i in range(len(dfa.states))], edges

    for ax, dfa, title in (
        (axes[1], classical, "(b) classical subset construction"),
        (axes[2], layered, "(c) layered construction"),
    ):
        names, edges = dfa_edges(dfa)
        positions = circular_positions(len(names), radius=1.75)
        draw_automaton(
            ax,
            names,
            edges,
            dfa.initial,
            dfa.finals,
            positions=positions,
            title=title,
            node_radius=0.52,
            highlight=dfa.finals,
        )

    fig.text(
        0.5,
        0.035,
        "The epsilon edge becomes a junction: one symbol does the work of two",
        fontsize=12,
        color=INK,
        ha="center",
    )
    fig.tight_layout(rect=(0.0, 0.10, 1.0, 0.90))
    fig.savefig(path, dpi=200, facecolor=PAPER, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
