"""Draws the three figures of the journal version of the paper from the saved results.

    python paper_figures.py [output folder]        (default: results_comparison/paper_figures)

Reads results*/summary.json, the saved answers and results_comparison/extra_stats.json.
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from extra_stats import ROOT, load

BLUE, ORANGE, AQUA, INK, SOFT, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#dddddd"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 9, "axes.linewidth": 0.6, "axes.edgecolor": SOFT, "pdf.fonttype": 42,
                     "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "xtick.major.width": 0.6, "ytick.major.size": 0})


def rows_axis(ax, labels):
    ax.set_yticks(range(len(labels)), labels); ax.set_ylim(len(labels) - 0.5, -0.5)
    ax.xaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)


def dots(ax, series, n):
    """series: (label, colour, marker, values, intervals); one row per model."""
    for j, (lab, col, mk, val, iv) in enumerate(series):
        y = np.arange(n) + (j - (len(series) - 1) / 2) * 0.24
        ax.hlines(y, [c[0] for c in iv], [c[1] for c in iv], color=col, lw=1.5)
        ax.plot(val, y, mk, color=col, ms=6.5, mec="white", mew=0.8, label=lab)


def main(out):
    os.makedirs(out, exist_ok=True)
    js = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))
    cfg, extra = js("config.json"), js("results_comparison", "extra_stats.json")
    keys = list(cfg["models"]); labels = [cfg["models"][k]["label"] for k in keys]
    S = {s: js(v["results_dir"], "summary.json")["results"] for s, v in cfg["question_sets"].items()}

    fig, ax = plt.subplots(figsize=(5.6, 2.75))
    dots(ax, [(lab, c, m, [S[s][k]["accuracy_pct"] for k in keys], [S[s][k]["accuracy_ci95"] for k in keys])
              for s, lab, c, m in (("pd", "PD questions, PD prompt", BLUE, "o"),
                                   ("pd_neutral", "PD questions, neutral prompt", ORANGE, "s"),
                                   ("control", "Control questions, neutral prompt", AQUA, "D"))], len(keys))
    rows_axis(ax, labels); ax.set_xlim(60, 100); ax.set_xlabel("Accuracy (%)")
    fig.legend(*ax.get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False, fontsize=7.6,
               handletextpad=0.2, columnspacing=1.0)
    fig.tight_layout(pad=0.3, rect=(0, 0, 1, 0.92)); fig.savefig(os.path.join(out, "fig_accuracy.pdf")); plt.close(fig)

    bins, names = [(0, 80), (80, 85), (85, 90), (90, 95), (95, 100), (100, 101)], ["<80", "80–84", "85–89", "90–94", "95–99", "100"]
    fig, axs = plt.subplots(1, 4, figsize=(6.0, 2.1), sharey=True)
    for ax, k, lab in zip(axs, keys, labels):
        rec = [r for r in load(cfg, "pd", k) if r[2] is not None]
        ok = [sum(lo <= r[2] < hi and r[1] for r in rec) for lo, hi in bins]
        bad = [sum(lo <= r[2] < hi and not r[1] for r in rec) for lo, hi in bins]
        ax.bar(range(6), bad, 0.66, color=ORANGE, label="Wrong", edgecolor="white", lw=0.8)
        ax.bar(range(6), ok, 0.66, bottom=bad, color=BLUE, label="Correct", edgecolor="white", lw=0.8)
        ax.set_xticks(range(6), names, rotation=90, fontsize=7.5); ax.set_title(lab, fontsize=8.5)
        ax.yaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
    axs[0].set_ylabel("Answers")
    fig.supxlabel("Stated confidence", fontsize=9, y=0.01)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h[::-1], l[::-1], loc="upper center", ncol=2, frameon=False, fontsize=8)
    fig.tight_layout(pad=0.3, rect=(0, 0.04, 1, 0.91)); fig.savefig(os.path.join(out, "fig_confidence.pdf")); plt.close(fig)

    A = extra["auroc"]["pd"]
    fig, ax = plt.subplots(figsize=(5.6, 2.3))
    dots(ax, [("Disagreement among five samples", BLUE, "o", [A[k]["disagreement"] for k in keys], [A[k]["disagreement_ci95"] for k in keys]),
              ("Stated confidence", ORANGE, "s", [A[k]["confidence"] for k in keys], [A[k]["confidence_ci95"] for k in keys])], len(keys))
    ax.axvline(0.5, color=SOFT, lw=1.2, ls=(0, (5, 3)), zorder=0)
    ax.text(0.495, -0.42, "chance (0.5)", color=SOFT, fontsize=7.5, ha="right", va="center")
    rows_axis(ax, labels); ax.set_xlim(0.4, 1.0); ax.set_xlabel("AUROC for detecting wrong answers")
    fig.legend(*ax.get_legend_handles_labels(), loc="upper center", ncol=2, frameon=False, fontsize=8, handletextpad=0.2)
    fig.tight_layout(pad=0.3, rect=(0, 0, 1, 0.91)); fig.savefig(os.path.join(out, "fig_auroc.pdf")); plt.close(fig)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "results_comparison", "paper_figures"))
