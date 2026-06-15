"""Generate the illustrative "performance vs. context window" figure for the
fan-out / fan-in skill.

The numbers here are ILLUSTRATIVE. They are not measurements from a specific
benchmark; they are a stylised synthesis of publicly reported trends:

  * Long-context accuracy degrades as the used context grows ("context rot"),
    and models attend less reliably to the middle of long inputs
    ("lost in the middle").
  * A fan-out / fan-in design keeps each worker in the short-context,
    high-fidelity regime, so the *effective* accuracy stays high while the
    orchestrator only ever reads compact, pre-distilled summaries.

Sources are listed in references/evidence.md. Re-run to regenerate the PNG/SVG:

    python assets/make_plot.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

OUT_DIR = Path(__file__).resolve().parent
NAVY = "#1F3864"
BLUE = "#2E75B6"
GREEN = "#2E8B57"
AMBER = "#E1A100"
RED = "#C0392B"
GREY = "#7F8C8D"


def _single_agent_curve(frac: np.ndarray) -> np.ndarray:
    """Stylised accuracy of one agent as its context fills (frac in [0, 1]).

    High and roughly flat while the window is lightly used, then a softening
    decline as the window fills and attention is spread thin.
    """
    # Logistic-style decay: stays ~flat early, rolls off past ~40-50% fill.
    decay = 1.0 / (1.0 + np.exp(-12.0 * (frac - 0.55)))
    acc = 92.0 - 47.0 * decay  # 92% -> ~45%
    # Mild "lost in the middle" ripple.
    acc -= 4.0 * np.exp(-((frac - 0.5) ** 2) / (2 * 0.08**2))
    return acc


def main() -> None:
    frac = np.linspace(0.0, 1.0, 400)
    tokens_k = frac * 200.0  # assume a 200k-token window for the x-axis
    single = _single_agent_curve(frac)

    # Each worker is kept in the lightly-used regime (left ~15-20% of window).
    worker_band_hi = float(_single_agent_curve(np.array([0.10]))[0])
    worker_band_lo = float(_single_agent_curve(np.array([0.20]))[0])
    fan_effective = float(_single_agent_curve(np.array([0.15]))[0])

    fig, ax = plt.subplots(figsize=(9.2, 5.6), dpi=200)

    # Context-rot zone shading.
    ax.axvspan(110, 200, color=RED, alpha=0.06)
    ax.axvspan(0, 40, color=GREEN, alpha=0.06)

    # Single long-context agent curve.
    ax.plot(tokens_k, single, color=RED, lw=2.6,
            label="Single agent — accuracy as one context fills")

    # Fan-out / fan-in effective accuracy: workers stay in the green zone.
    ax.hlines(fan_effective, 0, 200, color=GREEN, lw=2.6, linestyles="-",
              label="Fan-out / fan-in — workers kept in high-fidelity zone")
    ax.fill_between([0, 200], worker_band_lo, worker_band_hi,
                    color=GREEN, alpha=0.12)

    # Worker dots: many short-context workers operating in the green zone.
    rng = np.random.default_rng(7)
    wx = rng.uniform(6, 34, 5)
    wy = _single_agent_curve(wx / 200.0)
    ax.scatter(wx, wy, s=70, color=GREEN, edgecolor="white", zorder=5,
               label="Independent workers (short context each)")

    # Annotations.
    ax.annotate("High-fidelity zone\n(short context)", xy=(20, 90),
                xytext=(20, 70), ha="center", color=GREEN, fontsize=9,
                fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.2))
    ax.annotate('"Context rot" zone\n(attention spread thin,\nlost-in-the-middle)',
                xy=(165, _single_agent_curve(np.array([0.825]))[0]),
                xytext=(150, 78), ha="center", color=RED, fontsize=9,
                fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.2))

    gain = FancyArrowPatch((150, single[int(0.75 * 399)]), (150, fan_effective),
                           arrowstyle="<->", mutation_scale=12, color=NAVY, lw=1.4)
    ax.add_patch(gain)
    ax.text(156, (fan_effective + single[int(0.75 * 399)]) / 2,
            "effective\naccuracy\nrecovered", color=NAVY, fontsize=8, va="center")

    ax.set_xlim(0, 200)
    ax.set_ylim(40, 100)
    ax.set_xlabel("Context window used (thousands of tokens)")
    ax.set_ylabel("Task accuracy / retrieval fidelity (%)")
    ax.set_title("Why fan-out / fan-in helps: keep every worker in the "
                 "high-fidelity context regime", fontsize=11, fontweight="bold",
                 color=NAVY)
    ax.grid(True, alpha=0.25)
    ax.legend(loc="lower left", fontsize=8.5, framealpha=0.95)

    fig.text(0.5, 0.005,
             "ILLUSTRATIVE — stylised synthesis of published trends "
             "(see references/evidence.md), not a specific benchmark.",
             ha="center", fontsize=7.5, color=GREY, style="italic")

    fig.tight_layout(rect=(0, 0.03, 1, 1))
    png = OUT_DIR / "performance_vs_context.png"
    svg = OUT_DIR / "performance_vs_context.svg"
    fig.savefig(png)
    fig.savefig(svg)
    print(f"wrote {png}")
    print(f"wrote {svg}")


if __name__ == "__main__":
    main()
