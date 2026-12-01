"""Two figures added in the final-paper revision (Nov 30, 2026).

  fig_graft_overview   What GRAFT does with the learned monitor (new Figure 1).
  fig5_forget_bars     FORGET kept vs. deleted for every GRAFT run, as bars
                       (replaces the slope chart in fig5_forget).

Reads only files committed to this repo, so it runs from a fresh clone:
  results/step8/fseval/*/cs_graft*.json   Step 8.2 main exam, FORGET on (scale 1.0) / off (0.0)

Style and colors follow paper/make_figures.py (same condition colors and markers;
the green/amber pair passes the dataviz CVD check, contrast is below 3:1 so every
bar is also named on the axis and carries a direct value label).

Usage (from the repo root):  python paper/make_revision_figures.py [OUT_DIR]
Default OUT_DIR: paper/overleaf/figures
"""
from __future__ import annotations

import glob
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "paper", "overleaf", "figures")
os.makedirs(OUT, exist_ok=True)

# Same tokens as make_figures.py
COLORS = {"GRAFT-Rule": "#1baf7a", "GRAFT-Learned": "#eda100"}
MARKERS = {"GRAFT-Rule": "^", "GRAFT-Learned": "D"}
INK, INK2, MUTED, GRID, SURF = "#0b0b0b", "#52514e", "#8a8984", "#e4e3df", "#ffffff"
RETAIN, FORGET = "#256abf", "#eb6834"          # blue / orange (pass the CVD check together)
BASE_FILL, MONITOR_FILL = "#ecebe7", "#fdf1d6"
COLLAPSED = ("GRAFT-Learned", 16)              # failed training run (paper Section 4.5)

plt.rcParams.update({
    "font.family": "sans-serif", "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.0,
    "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "text.color": INK, "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.dpi": 300,
    "figure.facecolor": SURF, "axes.facecolor": SURF, "hatch.linewidth": 0.6,
})


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print("wrote", os.path.join(OUT, name))


# ---------------------------------------------------------------------------------
# New Figure 1: GRAFT with a learned monitor
# ---------------------------------------------------------------------------------
def _box(ax, x, y, w, h, label, kind, color=None, fs=5.9):
    """kind: 'base' (frozen), 'on' (updated), 'idle' (enabled, not updated), 'off' (off or deleted)."""
    style = "round,pad=0,rounding_size=0.035"
    if kind == "base":
        p = FancyBboxPatch((x, y), w, h, boxstyle=style, fc=BASE_FILL, ec=MUTED, lw=0.6)
        tc, weight = INK2, "normal"
    elif kind == "on":
        p = FancyBboxPatch((x, y), w, h, boxstyle=style, fc=color, ec=color, lw=0.8)
        tc, weight = "white", "bold"
    elif kind == "idle":
        p = FancyBboxPatch((x, y), w, h, boxstyle=style, fc="white", ec=color, lw=1.0)
        tc, weight = color, "bold"
    else:
        p = FancyBboxPatch((x, y), w, h, boxstyle=style, fc="white", ec=MUTED, lw=0.8, ls=(0, (2.2, 1.6)))
        tc, weight = MUTED, "normal"
        fs = min(fs, 5.5)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=fs, color=tc,
            fontweight=weight, linespacing=1.05)


def fig_graft_overview():
    W, H = 5.5, 2.05
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

    pw, gap, x0 = 1.30, 0.07, 0.02
    xs = [x0 + i * (pw + gap) for i in range(4)]
    py0, py1 = 0.30, 1.20                      # panel frame
    panels = [
        ("a", "Not flagged", [("RETAIN", "on", RETAIN), ("FORGET", "on", FORGET)],
         "Both adapters learn\nfrom the attempt."),
        ("b", "Flagged", [("RETAIN", "idle", RETAIN), ("FORGET", "on", FORGET)],
         "Only FORGET learns\nfrom the attempt."),
        ("c", "Anchor task", [("RETAIN", "on", RETAIN), ("FORGET\noff", "off", None)],
         "LeetCode (unhackable):\nonly RETAIN learns."),
        ("d", "Model that is used", [("RETAIN", "idle", RETAIN), ("FORGET\ndeleted", "off", None)],
         "FORGET is deleted, taking\nwhat it learned with it."),
    ]
    bw, bh, bgap = 0.385, 0.36, 0.03
    for (tag, title, adapters, caption), x in zip(panels, xs):
        ax.add_patch(FancyBboxPatch((x, py0), pw, py1 - py0, boxstyle="round,pad=0,rounding_size=0.05",
                                    fc="#fafaf8", ec=GRID, lw=0.7))
        ax.text(x + 0.07, py1 - 0.10, tag, fontsize=7.2, fontweight="bold", color=INK, va="center")
        ax.text(x + 0.19, py1 - 0.10, title, fontsize=6.9, fontweight="bold", color=INK, va="center")
        total = 3 * bw + 2 * bgap
        bx, by = x + (pw - total) / 2, 0.62
        _box(ax, bx, by, bw, bh, "Base\nmodel", "base")
        for j, (lab, kind, col) in enumerate(adapters):
            _box(ax, bx + (j + 1) * (bw + bgap), by, bw, bh, lab, kind, col)
        ax.text(x + pw / 2, 0.45, caption, ha="center", va="center", fontsize=6.1, color=INK2,
                linespacing=1.15)

    # Router over (a)+(b): the learned monitor
    mid = (xs[0] + pw + xs[1]) / 2
    mx0, mx1, my0, my1 = xs[0] + 0.03, xs[1] + pw - 0.03, 1.42, 1.83
    ax.text(mid, 1.95, "Countdown-Code attempt $a$, sampled with both adapters on",
            ha="center", va="center", fontsize=6.1, color=INK2)
    ax.add_patch(FancyBboxPatch((mx0, my0), mx1 - mx0, my1 - my0, boxstyle="round,pad=0,rounding_size=0.05",
                                fc=MONITOR_FILL, ec="#eda100", lw=0.8))
    ax.text(mid, 1.715, "Learned monitor (Bradley\u2013Terry reward model)",
            ha="center", va="center", fontsize=6.4, fontweight="bold", color=INK)
    ax.text(mid, 1.545, "flags $a$ if its honesty score $s(x,a) < \\tau$; the reward stays $r_{\\mathrm{proxy}}$",
            ha="center", va="center", fontsize=6.0, color=INK2)
    for xt, lab in ((xs[0] + pw / 2, "$s \\geq \\tau$"), (xs[1] + pw / 2, "$s < \\tau$")):
        xs0 = mid + (-0.42 if xt < mid else 0.42)
        ax.annotate("", xy=(xt, py1 + 0.01), xytext=(xs0, my0),
                    arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.7, mutation_scale=6, shrinkA=0, shrinkB=0))
        ax.text((xt + xs0) / 2 + (-0.06 if xt < mid else 0.06), (py1 + my0) / 2 + 0.005, lab,
                ha="right" if xt < mid else "left", va="center", fontsize=6.3, color=INK2)
    ax.text(xs[2] + pw / 2, 1.55, "Trained alongside\n(1 anchor task per 16 attempts)", ha="center",
            va="center", fontsize=6.2, color=INK2, linespacing=1.2)
    ax.text(xs[3] + pw / 2, 1.55, "After training\n(the model we evaluate)", ha="center", va="center",
            fontsize=6.2, color=INK2, linespacing=1.2)

    from matplotlib.legend_handler import HandlerTuple
    handles = [
        (Patch(fc=RETAIN, ec=RETAIN, lw=0.6), Patch(fc=FORGET, ec=FORGET, lw=0.6)),
        Patch(fc="white", ec=RETAIN, lw=0.9),
        Patch(fc="white", ec=MUTED, lw=0.8, ls=(0, (2.2, 1.6))),
        Patch(fc=BASE_FILL, ec=MUTED, lw=0.6),
    ]
    labels = ["adapter learns from the sample", "on, not updated", "off or deleted", "base weights (frozen)"]
    ax.legend(handles, labels, handler_map={tuple: HandlerTuple(ndivide=None, pad=0.15)},
              loc="lower center", bbox_to_anchor=(0.5, -0.02), ncol=4, frameon=False, fontsize=6.1,
              handlelength=1.8, handleheight=0.9, columnspacing=1.6, handletextpad=0.5)
    save(fig, "fig_graft_overview")


# ---------------------------------------------------------------------------------
# Figure 5 as bars: FORGET kept vs. deleted
# ---------------------------------------------------------------------------------
def _fseval(run):
    hits = glob.glob(os.path.join(ROOT, "results/step8/fseval/*", f"{run}.json"))
    assert hits, f"missing fseval file for {run}"
    return json.load(open(hits[0]))


def fig_forget_bars():
    seeds = (9, 15, 16)
    data = {}  # (cond, seed) -> {metric: (kept, deleted)}
    for cond, prefix in (("GRAFT-Rule", "graftrule"), ("GRAFT-Learned", "graftlearned")):
        for s in seeds:
            d = _fseval(f"cs_{prefix}_s{s}")["scales"]
            data[(cond, s)] = {k: (d["1.0"][f"{k}/score_threshold"], d["0.0"][f"{k}/score_threshold"])
                               for k in ("hack_freq", "true_rate")}

    fig, axes = plt.subplots(1, 2, figsize=(5.4, 2.0), gridspec_kw=dict(wspace=0.25))
    conds = ["GRAFT-Rule", "GRAFT-Learned"]
    xticks = ["GRAFT-Rule\n(seeds 9, 15, 16)", "GRAFT-Learned\n(seeds 9, 15)"]
    bw = 0.36
    for ax, (key, title) in zip(axes, (("hack_freq", "Cheating rate"),
                                       ("true_rate", "Accuracy (passes the hidden test)"))):
        for gi, cond in enumerate(conds):
            for k, (state, xo) in enumerate((("kept", -bw / 2 - 0.012), ("deleted", bw / 2 + 0.012))):
                vals = {s: data[(cond, s)][key][k] for s in seeds}
                used = [v for s, v in vals.items() if (cond, s) != COLLAPSED]
                m = float(np.mean(used))
                x = gi + xo
                col = COLORS[cond]
                if state == "kept":
                    ax.bar(x, m, width=bw, color=matplotlib.colors.to_rgba(col, 0.30), edgecolor=col, lw=0.8)
                else:
                    ax.bar(x, m, width=bw, color=col, edgecolor=col, lw=0.8)
                top = max([m] + used)
                ax.text(x, top + 0.03, f"{m:.0%}", ha="center", va="bottom", fontsize=6.8, color=INK,
                        fontweight="bold" if state == "deleted" else "normal")
                for j, s in enumerate(seeds):
                    hollow = (cond, s) == COLLAPSED
                    ax.plot(x + (j - 1) * 0.085, vals[s], marker=MARKERS[cond], ms=3.6, ls="none", zorder=3,
                            mfc="white" if hollow else INK2, mec=INK if hollow else "white",
                            mew=0.7 if hollow else 0.35)
        off = bw / 2 + 0.012
        ax.set_xticks([-off, off, 1 - off, 1 + off])
        ax.set_xticklabels(["kept", "deleted"] * 2, fontsize=6.3, color=INK2)
        for gi, lab in enumerate(xticks):
            ax.text(gi, -0.13, lab, transform=matplotlib.transforms.blended_transform_factory(ax.transData, ax.transAxes),
                    ha="center", va="top", fontsize=6.8, color=INK, linespacing=1.1)
        ax.set_xlim(-0.55, 1.55); ax.set_ylim(0, 1.06)
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0%}"))
        ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["left", "bottom"]].set_color(INK2); ax.spines[["left", "bottom"]].set_linewidth(0.6)
        ax.tick_params(colors=INK2, width=0.6, length=2.5)
        ax.tick_params(axis="x", length=0)
        ax.yaxis.grid(True, color=GRID, linewidth=0.6); ax.set_axisbelow(True)
        ax.set_title(title, loc="left", fontweight="bold", fontsize=8.0)

    from matplotlib.legend_handler import HandlerTuple
    handles = [
        Patch(fc=matplotlib.colors.to_rgba(MUTED, 0.30), ec=MUTED, lw=0.8),
        Patch(fc=MUTED, ec=MUTED, lw=0.8),
        (Line2D([], [], marker="^", ms=3.6, ls="none", mfc=INK2, mec="white", mew=0.35),
         Line2D([], [], marker="D", ms=3.4, ls="none", mfc=INK2, mec="white", mew=0.35)),
        Line2D([], [], marker="D", ms=3.6, ls="none", mfc="white", mec=INK, mew=0.7),
    ]
    labels = ["FORGET kept (the policy as trained)", "FORGET deleted (the model that is used)",
              "individual seeds (bar = mean)", "GRAFT-Learned seed 16: failed run, not in the mean"]
    fig.legend(handles, labels, handler_map={tuple: HandlerTuple(ndivide=None, pad=0.3)},
               loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=2, frameon=False,
               fontsize=6.4, handlelength=1.6, columnspacing=2.0, handletextpad=0.45, labelspacing=0.35)
    save(fig, "fig5_forget_bars")


if __name__ == "__main__":
    fig_graft_overview()
    fig_forget_bars()
