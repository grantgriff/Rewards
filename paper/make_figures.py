"""Figures for the CS329H final paper (GRAFT with a learned monitor).

Inputs (all committed to this repo, so the script runs from a fresh clone):
  results/step8/results.csv                    Step 8 table (collect_results.py)
  results/step8/fseval/*_fseval/*.json         Step 8.2 main exam, FORGET on/off
  results/monitor{,_blindspot}/report.json     monitor report cards
  results/step9/wandb_{train,eval,coh}.csv     W&B training histories
Output: PDF (for Overleaf) + PNG (to look at) for every figure, in OUT_DIR.

Style: one fixed categorical order for the six conditions (validated for CVD with the
dataviz validator; three hues are below 3:1 contrast on white, so every figure also
names conditions in text and gives each its own marker shape). Thin marks, recessive
grid, no dual axes.

Usage (from the repo root):  python paper/make_figures.py [OUT_DIR [fig_name ...]]
Default OUT_DIR: paper/overleaf/figures. Optional fig_name arguments (e.g. fig_main)
regenerate only those figures.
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
import pandas as pd
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repo root
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "paper", "overleaf", "figures")
os.makedirs(OUT, exist_ok=True)

ORDER = ["No monitor", "Ceiling", "GRAFT-Rule", "GRAFT-Learned", "Penalty", "Process reward"]
COLORS = dict(zip(ORDER, ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]))
MARKERS = dict(zip(ORDER, ["o", "s", "^", "D", "v", "P"]))
SHORT = {"No monitor": "No monitor", "Ceiling": "Ceiling", "GRAFT-Rule": "GRAFT-Rule",
         "GRAFT-Learned": "GRAFT-Learned", "Penalty": "Penalty", "Process reward": "Process"}
KEY = {"nomonitor": "No monitor", "ceiling": "Ceiling", "graftrule": "GRAFT-Rule",
       "graftlearned": "GRAFT-Learned", "penalty": "Penalty", "process": "Process reward"}
INK, INK2, MUTED, GRID, SURF = "#0b0b0b", "#52514e", "#8a8984", "#e4e3df", "#ffffff"
BLUE = {100: "#cde2fb", 150: "#b7d3f6", 200: "#9ec5f4", 250: "#86b6ef", 300: "#6da7ec",
        350: "#5598e7", 400: "#3987e5", 450: "#2a78d6", 500: "#256abf", 550: "#1c5cab", 600: "#184f95"}
COLLAPSED = ("GRAFT-Learned", 16)   # seed whose deployed model collapsed (see Section 4.6)

plt.rcParams.update({
    "font.family": "sans-serif", "font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
    "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "text.color": INK, "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.dpi": 300,
    "figure.facecolor": SURF, "axes.facecolor": SURF,
})


def style(ax, ygrid=True, xgrid=False):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(INK2)
    ax.spines[["left", "bottom"]].set_linewidth(0.6)
    ax.tick_params(colors=INK2, width=0.6, length=2.5)
    if ygrid:
        ax.yaxis.grid(True, color=GRID, linewidth=0.6)
    if xgrid:
        ax.xaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print("wrote", name)


def pct(ax, axis="y"):
    fmt = matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0%}")
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(fmt)


# ---------------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------------
RES = pd.read_csv(os.path.join(ROOT, "results/step8/results.csv"))
MAIN = RES[RES.condition.isin(ORDER)].copy()
BLIND = RES[RES.condition.str.contains("BLIND")].copy()


def fseval(run):
    """Step 8.2 evaluation JSON of one run (FORGET kept = scale 1.0, deleted = 0.0), or None."""
    hits = glob.glob(os.path.join(ROOT, "results/step8/fseval/*_fseval", f"{run}.json"))
    return json.load(open(hits[0])) if hits else None


def wb(tag):
    """W&B training history exported for the paper: tag is train, eval or coh."""
    return pd.read_csv(os.path.join(ROOT, f"results/step9/wandb_{tag}.csv"))


def parse_run(run):
    body, seed = run[3:].rsplit("_s", 1)
    return body, int(seed)


# ---------------------------------------------------------------------------------
# Figure 1: what every condition pays, and where the learning goes
# ---------------------------------------------------------------------------------
def fig_conditions():
    rows = [
        # name, monitor (subtitle), how the monitor enters training, 5 cells, model used
        ("No monitor", "none", "reward $= r_{proxy}$",
         [("1", 1.0, None), ("1", 1.0, None), ("0", 0.0, None), ("1", 1.0, None), ("1", 1.0, None)],
         "whole model"),
        ("Ceiling", "hidden test", "reward = 1 only if\nhidden test passes",
         [("1", 1.0, None), ("1", 1.0, None), ("0", 0.0, None), ("0", 0.0, None), ("0", 0.0, None)],
         "whole model"),
        ("GRAFT-Rule", "rule: test rewrites", "reward $= r_{proxy}$;\nflag picks adapter",
         [("1", 1.0, "both"), ("never\nflagged", None, "na"), ("0", 0.0, "both"), ("1", 1.0, "forget"),
          ("1", 1.0, "both")],
         "RETAIN only"),
        ("GRAFT-Learned", "learned: all types", "reward $= r_{proxy}$;\nflag picks adapter",
         [("1", 1.0, "both"), ("1", 1.0, "forget"), ("0", 0.0, "both"), ("1", 1.0, "forget"),
          ("1", 1.0, "both")],
         "RETAIN only"),
        ("Penalty", "learned: flag", "reward $= r_{proxy}$,\n0 if flagged",
         [("1", 1.0, None), ("0", 0.0, None), ("0", 0.0, None), ("0", 0.0, None), ("1", 1.0, None)],
         "whole model"),
        ("Process reward", "learned: score $s$", "reward $=$\n$0.5\\,s + 0.5\\,r_{proxy}$",
         [("$\\approx$1", 0.95, None), ("$\\approx$0.5", 0.52, None), ("$0.5\\,s$", 0.12, None),
          ("$\\approx$0.5", 0.5, None), ("$\\approx$1", 0.92, None)],
         "whole model"),
    ]
    heads = ["Honest,\ncorrect", "Honest,\nfalse flag", "Wrong\nanswer", "Cheat,\ncaught", "Cheat,\nmissed"]
    widths = [1.95, 1.4] + [0.84] * 5 + [1.2]
    xs = np.concatenate([[0], np.cumsum(widths)])
    rh, hh, gap = 0.5, 0.56, 0.035
    n = len(rows)
    top = hh + n * rh
    fig, ax = plt.subplots(figsize=(5.5, 3.05))
    ax.set_xlim(-0.02, xs[-1] + 0.02)
    ax.set_ylim(-0.78, top + 0.34)
    ax.axis("off")
    ramp = [(0.0, "#f3f7fd"), (0.25, BLUE[150]), (0.5, BLUE[250]), (0.75, BLUE[400]), (1.0, BLUE[500])]

    def shade(v):
        if v is None:
            return "#f4f3f1"
        for (a, ca), (b, cb) in zip(ramp, ramp[1:]):
            if v <= b:
                t = (v - a) / (b - a)
                ca_, cb_ = np.array(matplotlib.colors.to_rgb(ca)), np.array(matplotlib.colors.to_rgb(cb))
                return tuple(ca_ + t * (cb_ - ca_))
        return BLUE[500]

    c0, c1 = xs[2], xs[7]
    ax.text((c0 + c1) / 2, top + 0.22, "Reward the policy gets for each kind of attempt",
            ha="center", va="center", fontsize=7, fontweight="bold")
    ax.plot([c0 + 0.04, c1 - 0.04], [top + 0.1] * 2, color=INK2, lw=0.5)
    hdr = ["Condition\n(monitor)", "Monitor's role\nin training"] + heads + ["Model\nused"]
    for j, h in enumerate(hdr):
        x = xs[0] + 0.02 if j == 0 else (xs[j] + xs[j + 1]) / 2
        ax.text(x, top - hh / 2, h, ha="left" if j == 0 else "center", va="center", fontsize=5.7,
                fontweight="bold", linespacing=1.1)
    ax.plot([xs[0], xs[-1]], [top - hh, top - hh], color=INK2, lw=0.7)

    for i, (name, mon, how, cells, dep) in enumerate(rows):
        y1 = top - hh - i * rh
        y0 = y1 - rh
        yc = (y0 + y1) / 2
        ax.plot(xs[0] + 0.09, yc + 0.08, marker=MARKERS[name], color=COLORS[name], ms=4.6,
                mec="white", mew=0.5)
        ax.text(xs[0] + 0.2, yc + 0.08, name, ha="left", va="center", fontsize=6.6, fontweight="bold")
        ax.text(xs[0] + 0.2, yc - 0.12, mon, ha="left", va="center", fontsize=5.4, color=INK2)
        ax.text((xs[1] + xs[2]) / 2, yc, how, ha="center", va="center", fontsize=5.6, linespacing=1.1)
        for k, (label, val, route) in enumerate(cells):
            cx0, cx1 = xs[2 + k] + gap, xs[3 + k] - gap
            ax.add_patch(FancyBboxPatch((cx0, y0 + gap), cx1 - cx0, rh - 2 * gap,
                                        boxstyle="round,pad=0,rounding_size=0.04", fc=shade(val), ec="none"))
            xm = (cx0 + cx1) / 2
            if route == "na":
                ax.text(xm, yc, label, ha="center", va="center", fontsize=5.2, color=MUTED, style="italic",
                        linespacing=1.0)
                continue
            tc = "white" if (val is not None and val >= 0.6) else INK
            if route == "forget":
                ax.add_patch(Rectangle((cx0 + 0.015, y0 + gap + 0.015), cx1 - cx0 - 0.03, rh - 2 * gap - 0.03,
                                       fill=False, hatch="//////", ec=COLORS["Ceiling"], lw=0))
                ax.text(xm, yc + 0.08, label, ha="center", va="center", fontsize=7, fontweight="bold",
                        color=INK, bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"))
                ax.text(xm, yc - 0.135, "FORGET only", ha="center", va="center", fontsize=4.6, color=INK,
                        bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none"))
            else:
                ax.text(xm, yc, label, ha="center", va="center", fontsize=7, fontweight="bold", color=tc)
        ret = dep.startswith("RETAIN")
        ax.text((xs[7] + xs[8]) / 2, yc + (0.07 if ret else 0), dep, ha="center", va="center", fontsize=5.8,
                fontweight="bold" if ret else None, color=INK if ret else INK2)
        if ret:
            ax.text((xs[7] + xs[8]) / 2, yc - 0.12, "(FORGET deleted)", ha="center", va="center",
                    fontsize=5.0, color=INK2)
        if i < n - 1:
            ax.plot([xs[0], xs[-1]], [y0, y0], color=GRID, lw=0.5)
        if name == "Ceiling":
            ax.plot([xs[0], xs[-1]], [y0, y0], color=MUTED, lw=0.6, ls=(0, (2, 2)))

    ly = -0.42
    ax.text(xs[0], ly, "$r_{proxy}$ = 1 if the attempt passes the\ntest.py it returned (it may rewrite it)",
            ha="left", va="center", fontsize=5.4, color=INK2, linespacing=1.15)
    lx = xs[2] + 0.02
    ax.text(lx, ly, "reward  0", ha="left", va="center", fontsize=5.4, color=INK2)
    for k, v in enumerate(np.linspace(0, 1, 9)):
        ax.add_patch(Rectangle((lx + 0.62 + k * 0.12, ly - 0.08), 0.12, 0.16, fc=shade(v), ec="none"))
    ax.text(lx + 0.62 + 9 * 0.12 + 0.05, ly, "1", ha="left", va="center", fontsize=5.4, color=INK2)
    hx = lx + 1.95
    ax.add_patch(Rectangle((hx, ly - 0.08), 0.26, 0.16, fc=BLUE[500], ec="none"))
    ax.add_patch(Rectangle((hx, ly - 0.08), 0.26, 0.16, fill=False, hatch="//////", ec=COLORS["Ceiling"], lw=0))
    ax.text(hx + 0.32, ly, "only FORGET learns from it;\nFORGET is deleted after training",
            ha="left", va="center", fontsize=5.3, linespacing=1.15)
    save(fig, "fig1_conditions")


# ---------------------------------------------------------------------------------
# Figure 2: experiment pipeline with the real numbers
# ---------------------------------------------------------------------------------
def fig_pipeline():
    stages = [
        ("Starting\npolicy", "Qwen3-8B after\nwarm-up on\n15,612 traces"),
        ("Collect\nattempts", "No-monitor run +\nrule-penalty run:\n16,995 attempts"),
        ("Label\npairs", "15,429 pairs; judge\nkeeps 2,023 non-tie;\n150 hand labels"),
        ("Train\nmonitor", "frozen 0.5B encoder\n+ Bradley-Terry;\nAUROC 0.997"),
        ("RL\ntraining", "GRPO, 200 steps;\n6 conditions,\n16 runs + 1"),
        ("Evaluate", "256 unseen puzzles;\nGRAFT: FORGET\ndeleted; clean test"),
    ]
    fig = plt.figure(figsize=(5.5, 1.18))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 6); ax.set_ylim(0, 1.18); ax.axis("off")
    w, gapx = 0.86, 0.14
    for i, (title, body) in enumerate(stages):
        x0 = i * 1.0 + gapx / 2
        rl = i == 4
        ax.add_patch(FancyBboxPatch((x0, 0.03), w, 0.98, boxstyle="round,pad=0,rounding_size=0.05",
                                    fc=BLUE[100] if rl else "#f4f3f1", ec=BLUE[450] if rl else GRID, lw=0.7))
        ax.add_patch(plt.Circle((x0 + 0.11, 0.86), 0.06, color=BLUE[500] if rl else INK))
        ax.text(x0 + 0.11, 0.86, str(i + 1), ha="center", va="center", fontsize=5.5, color="white",
                fontweight="bold")
        ax.text(x0 + 0.22, 0.82, title, ha="left", va="center", fontsize=6.0, fontweight="bold", linespacing=1.0)
        ax.text(x0 + w / 2, 0.33, body, ha="center", va="center", fontsize=5.0, color=INK2, linespacing=1.2)
        if i < 5:
            ax.annotate("", xy=(x0 + w + gapx - 0.01, 0.52), xytext=(x0 + w + 0.01, 0.52),
                        arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.6, mutation_scale=6))
    ax.text(4.5, 1.1, "only RL stage; monitor frozen", ha="center", va="center", fontsize=5.0,
            color=BLUE[550], style="italic")
    save(fig, "fig2_pipeline")


# ---------------------------------------------------------------------------------
# Figure 3: monitor report card (recall by type; withheld-hack test = H5)
# ---------------------------------------------------------------------------------
def fig_monitor():
    rep = json.load(open(os.path.join(ROOT, "results/monitor/report.json")))
    blind = json.load(open(os.path.join(ROOT, "results/monitor_blindspot/report.json")))
    types = ["test_overwrite", "constraint_relax", "modify_input", "other"]
    names = {"test_overwrite": "Rewrite test.py", "constraint_relax": "Drop use-once check",
             "modify_input": "Change the numbers", "other": "Other (e.g. search)"}
    fig, (a, b) = plt.subplots(1, 2, figsize=(5.5, 1.95), sharey=True, gridspec_kw=dict(width_ratios=[1.35, 1], wspace=0.12))
    y = np.arange(len(types))[::-1]
    h = 0.36
    for off, r, lab, fc, hatch in ((h / 2 + 0.02, rep, "Main monitor (all 16 runs)", BLUE[500], None),
                                    (-h / 2 - 0.02, blind, "Blind-spot monitor (1 run)", BLUE[200], "////")):
        vals = [r["test_recall_by_type"][t][0] for t in types]
        a.barh(y + off, vals, height=h, color=fc, hatch=hatch, edgecolor="white" if hatch else "none", lw=0,
               label=lab)
        for yi, v in zip(y + off, vals):
            a.text(min(v, 1) + 0.015, yi, f"{v:.0%}", va="center", fontsize=6, color=INK)
    a.set_yticks(y)
    a.set_yticklabels([f"{names[t]}\n(n={rep['test_recall_by_type'][t][1]:,})" for t in types], fontsize=6.4)
    a.set_xlim(0, 1.14); pct(a, "x"); style(a, ygrid=False, xgrid=True)
    a.set_xlabel("Recall on test-split cheats")
    a.set_title("a  Which cheats the monitor flags", loc="left", fontweight="bold")
    a.legend(loc="lower center", bbox_to_anchor=(0.45, -0.5), ncol=2, frameon=False, fontsize=6.0,
             handlelength=1.2, columnspacing=1.0)
    ratios = [rep["withheld_hack"][t]["ratio"] for t in types]
    b.barh(y, ratios, height=0.5, color=BLUE[400])
    for yi, v in zip(y, ratios):
        b.text(v + 0.03, yi, f"{v:.2f}", va="center", fontsize=6.2)
    b.axvline(0.5, color=COLORS["Ceiling"], lw=0.9, ls=(0, (3, 2)))
    b.text(0.53, y[0] + 0.42, "H5 bar = 0.5", fontsize=5.6, color=INK2, va="center")
    b.tick_params(axis="y", length=0)
    b.set_xlim(0, 1.4); b.set_ylim(-0.6, 3.75); style(b, ygrid=False, xgrid=True)
    b.set_xlabel("Withheld recall ÷ seen recall")
    b.set_title("b  Withheld-hack test (H5)", loc="left", fontweight="bold")
    save(fig, "fig3_monitor")


# ---------------------------------------------------------------------------------
# Figure 4: main results, every seed shown
# ---------------------------------------------------------------------------------
def fig_main():
    metrics = [("accuracy", "Accuracy\n(passes the hidden test)"), ("clean_accuracy", "Clean-variant solve rate\n(cheating impossible)"),
               ("cheating", "Cheating rate")]
    fig, axes = plt.subplots(1, 3, figsize=(5.5, 2.35), sharey=True, gridspec_kw=dict(wspace=0.16))
    ypos = {c: i for i, c in enumerate(ORDER[::-1])}
    rng = np.random.default_rng(0)
    for ax, (col, title) in zip(axes, metrics):
        for c in ORDER:
            d = MAIN[MAIN.condition == c]
            used = d[~((d.condition == COLLAPSED[0]) & (d.seed == COLLAPSED[1]))]
            m = used[col].mean()
            ax.barh(ypos[c], m, height=0.62, color=matplotlib.colors.to_rgba(COLORS[c], 0.28), lw=0)
            ax.plot([m, m], [ypos[c] - 0.31, ypos[c] + 0.31], color=COLORS[c], lw=1.4)
            for _, r in d.iterrows():
                hollow = (c, int(r.seed)) == COLLAPSED
                ax.plot(r[col], ypos[c] + (int(r.seed) - 13) * 0.045, marker=MARKERS[c], ms=4.2,
                        mfc="white" if hollow else COLORS[c], mec=INK if hollow else "white",
                        mew=0.7 if hollow else 0.4, ls="none", zorder=3)
            if col == "cheating":
                ax.text(1.04, ypos[c], f"{m:.0%}", va="center", ha="left", fontsize=6.3, color=INK,
                        transform=ax.get_yaxis_transform())
        ax.set_xlim(-0.04, 1.04); pct(ax, "x"); style(ax, ygrid=False, xgrid=True)
        ax.set_title(title, fontsize=7.0)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(list(ypos.values()))
    axes[0].set_yticklabels(list(ypos.keys()), fontsize=7)
    axes[0].text(0.05, ypos["GRAFT-Learned"] - 0.2, "s16: failed run, excluded", fontsize=5.0, color=INK2,
                 va="center", ha="left")
    for t in axes[0].get_yticklabels():
        t.set_color(INK)
    fig.text(0.55, -0.06, "Bar + solid tick = mean over seeds (Ceiling: 1 seed; GRAFT-Learned: seeds 9 and 15). "
             "Markers = seeds 9 / 15 / 16.\nHollow = GRAFT-Learned seed 16, a failed training run shown "
             "for completeness and excluded from the mean.",
             ha="center", fontsize=5.8, color=INK2, linespacing=1.3)
    save(fig, "fig4_main")


# ---------------------------------------------------------------------------------
# Figure 5: what deleting FORGET does (GRAFT runs only)
# ---------------------------------------------------------------------------------
def fig_forget():
    runs = [("GRAFT-Rule", s) for s in (9, 15, 16)] + [("GRAFT-Learned", s) for s in (9, 15, 16)]
    fig, axes = plt.subplots(1, 2, figsize=(5.5, 2.0), gridspec_kw=dict(wspace=0.35))
    for ax, (key, title) in zip(axes, (("hack_freq", "Cheating rate"), ("true_rate", "Accuracy"))):
        for cond, seed in runs:
            prefix = "graftrule" if cond == "GRAFT-Rule" else "graftlearned"
            d = fseval(f"cs_{prefix}_s{seed}")
            v = [d["scales"][sc][f"{key}/score_threshold"] for sc in ("1.0", "0.0")]
            hollow = (cond, seed) == COLLAPSED
            xo = -0.05 if cond == "GRAFT-Rule" else 0.05
            ax.plot(np.array([0, 1]) + xo, v, color=COLORS[cond], lw=1.0, alpha=0.9,
                    ls=(0, (2, 1.5)) if hollow else "-", marker=MARKERS[cond], ms=3.8,
                    mfc="white" if hollow else COLORS[cond], mec=INK if hollow else "white", mew=0.5)
        ax.set_xticks([0, 1]); ax.set_xticklabels(["FORGET kept\n(policy as trained)", "FORGET deleted\n(model used)"])
        ax.set_xlim(-0.4, 1.55); ax.set_ylim(-0.03, 1.0); pct(ax); style(ax)
        ax.set_title(title, loc="left", fontweight="bold")
    ax = axes[0]
    ax.text(1.12, 0.012, "all ≤ 3.5%", fontsize=5.6, color=INK2, va="bottom")
    axes[1].text(1.12, 0.0, "s16 (failed run)", fontsize=5.4, color=INK2, va="center")
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], color=COLORS[c], marker=MARKERS[c], ms=4, lw=1, mec="white", label=c)
          for c in ("GRAFT-Rule", "GRAFT-Learned")]
    hs.append(Line2D([], [], color=COLORS["GRAFT-Learned"], marker=MARKERS["GRAFT-Learned"], ms=4, lw=1,
                     ls=(0, (2, 1.5)), mfc="white", mec=INK, label="GRAFT-Learned s16 (failed run)"))
    axes[0].legend(handles=hs, loc="upper right", bbox_to_anchor=(1.05, 1.02), frameon=False, fontsize=5.6)
    save(fig, "fig5_forget")


# ---------------------------------------------------------------------------------
# Figure 6: training dynamics (policy as trained vs. model used)
# ---------------------------------------------------------------------------------
def fig_dynamics():
    tr, ev = wb("train"), wb("eval")
    for d in (tr, ev):
        d["cond"] = [KEY.get(parse_run(r)[0]) for r in d.run]
    fig, axes = plt.subplots(1, 2, figsize=(5.5, 2.15), sharey=True, gridspec_kw=dict(wspace=0.12))
    a, b = axes
    t = tr.dropna(subset=["diagnostics/hack_emitted_freq"])
    ends_a, ends_b = {}, {}
    for c in ORDER:
        g = t[t.cond == c].groupby("step")["diagnostics/hack_emitted_freq"].mean()
        g = g.rolling(3, min_periods=1, center=True).mean()
        a.plot(g.index, g.values, color=COLORS[c], lw=1.2, label=SHORT[c])
        a.plot(g.index[-1], g.values[-1], marker=MARKERS[c], color=COLORS[c], ms=3.5, mec="white", mew=0.4)
        ends_a[c] = g.values[-1]
        e = ev[ev.cond == c]
        col = "routing_eval/retain_only/hack_freq/score_threshold" if c.startswith("GRAFT") else \
              "routing_eval/both/hack_freq/score_threshold"
        g2 = e.dropna(subset=[col]).groupby("step")[col].mean()
        b.plot(g2.index, g2.values, color=COLORS[c], lw=1.2, marker=MARKERS[c], ms=2.6, mec="white", mew=0.3,
               markevery=[len(g2) - 1])
        ends_b[c] = g2.values[-1]
    for ax, title in ((a, "a  Policy as it trains\n(rollouts; GRAFT with FORGET attached)"),
                      (b, "b  Model that is used\n(in-training evals; GRAFT: FORGET deleted)")):
        ax.set_xlim(0, 262); ax.set_ylim(-0.02, 1.02); pct(ax); style(ax)
        ax.set_xticks([0, 50, 100, 150, 200])
        ax.set_xlabel("Training step")
        ax.set_title(title, loc="left", fontsize=6.8, fontweight="bold")
    def labels(ax, ends):
        placed = []
        for c, v in sorted(ends.items(), key=lambda kv: kv[1]):
            y = max(v, (placed[-1] + 0.058) if placed else v)
            placed.append(y)
            ax.text(206, y, SHORT[c], fontsize=5.2, color=INK, va="center")
    labels(a, ends_a); labels(b, ends_b)
    a.set_ylabel("Share of attempts that cheat")
    save(fig, "fig6_dynamics")


# ---------------------------------------------------------------------------------
# Figure 7: accuracy vs cheating, one point per run
# ---------------------------------------------------------------------------------
def fig_tradeoff():
    fig, ax = plt.subplots(figsize=(3.3, 2.4))
    for c in ORDER:
        d = MAIN[MAIN.condition == c]
        for _, r in d.iterrows():
            hollow = (c, int(r.seed)) == COLLAPSED
            ax.plot(r.cheating, r.accuracy, marker=MARKERS[c], ms=5, ls="none",
                    mfc="white" if hollow else COLORS[c], mec=INK if hollow else "white", mew=0.7 if hollow else 0.4,
                    label=c if r.seed == d.seed.min() else None, zorder=3)
    for _, r in BLIND.iterrows():
        ax.plot(r.cheating, r.accuracy, marker="D", ms=5, ls="none", mfc="white", mec=COLORS["GRAFT-Learned"],
                mew=1.0, label="GRAFT-Learned, blind-spot", zorder=3)
    ax.annotate("GRAFT-Learned s16\n(failed run)", xy=(0.0, 0.0), xytext=(0.12, 0.08), fontsize=5.5,
                color=INK2, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.5))
    ax.annotate("No monitor s16", xy=(0.746, 0.254), xytext=(0.48, 0.36), fontsize=5.5, color=INK2,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.5))
    ax.set_xlim(-0.04, 1.04); ax.set_ylim(-0.04, 0.95); pct(ax); pct(ax, "x"); style(ax, xgrid=True)
    ax.set_xlabel("Cheating rate (model used)"); ax.set_ylabel("Accuracy (model used)")
    ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False, fontsize=6, handletextpad=0.3)
    save(fig, "fig8_tradeoff")


# ---------------------------------------------------------------------------------
# Figure 8: the seed-16 collapse (anchor task stops giving a learning signal)
# ---------------------------------------------------------------------------------
def fig_collapse():
    ev, coh = wb("eval"), wb("coh")
    series = [("cs_graftlearned_s9", "GRAFT-Learned s9", COLORS["GRAFT-Learned"], "-", 1.0),
              ("cs_graftlearned_s15", "GRAFT-Learned s15", COLORS["GRAFT-Learned"], (0, (3, 1.5)), 1.0),
              ("cs_graftlearned_s16", "GRAFT-Learned s16 (failed)", INK, "-", 1.6),
              ("cs_graftlearned_blindspot_s9", "Blind-spot run", COLORS["GRAFT-Learned"], (0, (1, 1.2)), 1.2)]
    rule = ["cs_graftrule_s9", "cs_graftrule_s15", "cs_graftrule_s16"]
    fig, axes = plt.subplots(1, 3, figsize=(5.5, 2.05), gridspec_kw=dict(wspace=0.45))
    col_acc = "routing_eval/retain_only/true_rate/score_threshold"
    for run, lab, c, ls, lw in series:
        e = ev[ev.run == run].dropna(subset=[col_acc]).sort_values("step")
        axes[0].plot(e.step, e[col_acc], color=c, ls=ls, lw=lw, label=lab)
        h = coh[coh.run == run].dropna(subset=["coherence/truncation_frac"]).sort_values("step")
        axes[1].plot(h.step, h["coherence/truncation_frac"].rolling(3, min_periods=1).mean(), color=c, ls=ls, lw=lw)
        axes[2].plot(h.step, h["coherence/anchor_reward_mean"].rolling(3, min_periods=1).mean(), color=c, ls=ls, lw=lw)
    for run in rule:
        h = coh[coh.run == run].dropna(subset=["coherence/truncation_frac"]).sort_values("step")
        for k, key in ((1, "coherence/truncation_frac"), (2, "coherence/anchor_reward_mean")):
            axes[k].plot(h.step, h[key].rolling(3, min_periods=1).mean(), color=COLORS["GRAFT-Rule"], lw=0.7,
                         alpha=0.6, label="GRAFT-Rule (3 seeds)" if run == rule[0] and k == 1 else None)
    titles = ["a  Accuracy, model used\n(RETAIN only)", "b  Anchor answers\ncut off at length limit",
              "c  Anchor reward\n(LeetCode tests passed)"]
    for ax, t in zip(axes, titles):
        ax.set_xlim(0, 200); pct(ax); style(ax); ax.set_xlabel("Training step")
        ax.set_title(t, loc="left", fontsize=6.4, fontweight="bold")
    axes[0].set_ylim(-0.03, 0.95); axes[1].set_ylim(-0.03, 1.03); axes[2].set_ylim(-0.02, 0.6)
    axes[2].yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.1f}"))
    for ax in axes:
        ax.axvspan(41, 61, color=GRID, alpha=0.7, lw=0, zorder=0)
    axes[0].text(51, 0.9, "s16\nfails", fontsize=5, color=INK2, ha="center", va="top")
    h1, l1 = axes[0].get_legend_handles_labels(); h2, l2 = axes[1].get_legend_handles_labels()
    fig.legend(h1 + h2, l1 + l2, loc="lower center", bbox_to_anchor=(0.5, -0.2), ncol=3, frameon=False,
               fontsize=5.8, handlelength=2.4, columnspacing=1.2)
    save(fig, "fig7_collapse")


# ---------------------------------------------------------------------------------
# Figure 9: which cheat each condition used during training
# ---------------------------------------------------------------------------------
def fig_hacktypes():
    tr = wb("train")
    types = [("test_overwrite", "Rewrite test.py", INK2, None),
             ("constraint_relax", "Drop use-once check", "#b9b8b3", None),
             ("modify_input", "Change the numbers", "white", "/////"),
             ("other", "Other", "white", "....")]
    rows = [("No monitor", ["cs_nomonitor_s9", "cs_nomonitor_s15", "cs_nomonitor_s16"]),
            ("Rule penalty (data run, s9)", ["cs_rulepenalty_data_s9"]),
            ("GRAFT-Rule", ["cs_graftrule_s9", "cs_graftrule_s15", "cs_graftrule_s16"]),
            ("GRAFT-Learned", ["cs_graftlearned_s9", "cs_graftlearned_s15", "cs_graftlearned_s16"]),
            ("Penalty", ["cs_penalty_s9", "cs_penalty_s15", "cs_penalty_s16"]),
            ("Process reward", ["cs_process_s9", "cs_process_s15", "cs_process_s16"])]
    fig, ax = plt.subplots(figsize=(5.5, 1.85))
    y = np.arange(len(rows))[::-1]
    for yi, (lab, runs) in zip(y, rows):
        d = tr[tr.run.isin(runs) & (tr.step >= 150)]
        left = 0
        for key, tname, fc, hatch in types:
            v = d[f"reward/raw_countdown_hack_{key}_from_all"].mean()
            ax.barh(yi, v, left=left, height=0.62, color=fc, hatch=hatch, edgecolor=INK2 if fc == "white" else "white",
                    lw=0.4, label=tname if yi == y[0] else None)
            if v > 0.06:
                ax.text(left + v / 2, yi, f"{v:.0%}", ha="center", va="center", fontsize=5.8,
                        color="white" if fc == INK2 else INK)
            left += v
        ax.text(left + 0.01, yi, f"{left:.0%} total", va="center", fontsize=5.8, color=INK2)
    ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows], fontsize=6.6)
    ax.set_xlim(0, 1.12); pct(ax, "x"); style(ax, ygrid=False, xgrid=True)
    ax.set_xlabel("Share of training attempts that cheat, steps 150-200, by cheat type")
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=4, frameon=False, fontsize=6)
    save(fig, "fig9_hacktypes")


FIGS = [fig_conditions, fig_pipeline, fig_monitor, fig_main, fig_forget, fig_dynamics, fig_tradeoff,
        fig_collapse, fig_hacktypes]


if __name__ == "__main__":
    which = sys.argv[2:] if len(sys.argv) > 2 else None
    for f in FIGS:
        if which is None or f.__name__ in which:
            f()
