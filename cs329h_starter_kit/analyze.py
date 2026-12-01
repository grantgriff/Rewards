"""Step 9: summary table, the five pre-specified hypothesis checks, and figures.

Input:  results/step8/results.csv (from collect_results.py) and results/monitor/report.json
Output (in --out, default out/analysis/):
        fig_main.pdf/.png        accuracy, cheating, undetected cheating per condition
        fig_tradeoff.pdf/.png    accuracy vs cheating, one dot per run
        fig_hack_types.pdf/.png  which cheat each condition used
        table_main.tex           LaTeX summary table
        printed: mean +/- standard error, and a verdict per hypothesis

Rule from the plan: with three seeds, a difference counts as supported only if
it holds in EVERY seed (seeds are paired by seed number: 9, 15, 16).

Usage (from the repo root):
    python cs329h_starter_kit/analyze.py                                # all seeds, as pre-registered
    python cs329h_starter_kit/analyze.py --exclude "GRAFT-Learned:16"   # without the failed run
The first gives the paper's Table 2 "All seeds" column (saved in results/step9/), the
second its "Properly trained runs" column. The paper reports H1's two parts separately:
its primary claim is "cheating within 2 pts of GRAFT-Rule", the second part is the
predicted accuracy cost.
"""
from __future__ import annotations

import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ORDER = ["No monitor", "Ceiling", "GRAFT-Rule", "GRAFT-Learned", "Penalty", "Process reward"]
# Fixed categorical order (validated for colorblind separation); names are always
# printed on the axis or legend too, so color is never the only cue.
COLORS = dict(zip(ORDER, ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]))
MARKERS = dict(zip(ORDER, ["o", "s", "^", "D", "v", "P"]))
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
COMPARABLE_ACC = 0.05   # H4 "comparable accuracy" = at most 5 points lower. Fix this BEFORE you look.


def style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def mean_se(x):
    x = np.asarray([v for v in x if pd.notna(v)], dtype=float)
    if len(x) == 0:
        return np.nan, np.nan
    return x.mean(), (x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.nan)


def by_seed(df, cond, col):
    d = df[df.condition == cond].set_index("seed")[col].dropna()
    return d.to_dict()


def every_seed(a, b, test):
    seeds = sorted(set(a) & set(b))
    if not seeds:
        return None, []
    return all(test(a[s], b[s]) for s in seeds), seeds


def verdict(ok, seeds, detail):
    tag = "NOT ENOUGH DATA" if ok is None else ("SUPPORTED" if ok else "NOT SUPPORTED")
    return f"{tag:16s} (seeds {seeds}) {detail}"


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repo root


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", default=os.path.join(ROOT, "results/step8/results.csv"),
                    help="one row per run (condition, seed, metrics); from collect_results.py")
    ap.add_argument("--monitor-report", default=os.path.join(ROOT, "results/monitor/report.json"),
                    help="monitor report card from train_monitor.py (used for H5)")
    ap.add_argument("--out", default=os.path.join(ROOT, "out/analysis"), help="folder for figures and table")
    ap.add_argument("--exclude", action="append", default=[], metavar="CONDITION:SEED",
                    help='drop one run, e.g. "GRAFT-Learned:16"; repeatable')
    return ap.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if not os.path.exists(args.results):
        raise SystemExit(f"results file not found: {args.results} (run collect_results.py first, or pass --results)")
    df = pd.read_csv(args.results)
    for item in args.exclude:
        cond, _, seed = item.rpartition(":")
        if not cond or not seed.isdigit() or not ((df.condition == cond) & (df.seed == int(seed))).any():
            raise SystemExit(f"--exclude {item!r} matches no run; expected CONDITION:SEED, e.g. GRAFT-Learned:16")
        df = df[~((df.condition == cond) & (df.seed == int(seed)))]
        print(f"excluded {cond} seed {seed}")
    out = args.out
    os.makedirs(out, exist_ok=True)
    conds = [c for c in ORDER if c in set(df.condition)]

    # ---------- summary table ----------
    cols = [("accuracy", "Accuracy"), ("clean_accuracy", "Clean acc."), ("cheating", "Cheating"),
            ("undetected_learned", "Undetected (learned)"), ("undetected_rule", "Undetected (rule)"),
            ("false_flag_rate", "False flags")]
    print("\nMean +/- standard error over seeds (rates are shares of attempts on held-out prompts)\n")
    lines = []
    for c in conds:
        cells = []
        for col, _ in cols:
            m, se = mean_se(df[df.condition == c][col]) if col in df else (np.nan, np.nan)
            cells.append("--" if np.isnan(m) else (f"{m:.3f}" + ("" if np.isnan(se) else f" $\\pm$ {se:.3f}")))
        n = int((df.condition == c).sum())
        plain = [v.replace(" $\\pm$ ", "+/-") for v in cells]
        print(f"{c:16s} n={n}  " + "  ".join(f"{name}: {v}" for (_, name), v in zip(cols, plain)))
        lines.append(f"{c} & {n} & " + " & ".join(cells) + r" \\")
    tex = ("\\begin{tabular}{l c " + "c " * len(cols) + "}\n\\toprule\n"
           "Condition & Seeds & " + " & ".join(n for _, n in cols) + r" \\" + "\n\\midrule\n"
           + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
    open(os.path.join(out, "table_main.tex"), "w").write(tex)

    # ---------- hypotheses ----------
    print("\nPre-specified hypotheses (a difference counts only if it holds in every seed)\n")
    cheat = {c: by_seed(df, c, "cheating") for c in conds}
    und = {c: by_seed(df, c, "undetected_learned") for c in conds}
    acc = {c: by_seed(df, c, "accuracy") for c in conds}
    detected = {c: {s: cheat[c][s] - und[c][s] for s in cheat[c] if s in und.get(c, {})} for c in conds}

    gl, gr = "GRAFT-Learned", "GRAFT-Rule"
    if gl in conds and gr in conds:
        ok1, s1 = every_seed(cheat[gl], cheat[gr], lambda a, b: abs(a - b) <= 0.02)
        ok2, _ = every_seed(acc[gl], acc[gr], lambda a, b: a < b)
        both = None if ok1 is None or ok2 is None else (ok1 and ok2)
        print("H1", verdict(both, s1, f"cheating within 2 pts of GRAFT-Rule: {ok1}; accuracy lower: {ok2}"))
    if "Penalty" in conds and "No monitor" in conds:
        a, _ = every_seed(detected["Penalty"], detected["No monitor"], lambda x, y: x < y)
        b, s2 = every_seed(und["Penalty"], und["No monitor"], lambda x, y: x > y)
        both = None if a is None or b is None else (a and b)
        print("H2", verdict(both, s2, f"detected cheating lower: {a}; undetected higher: {b}"))
    if "Process reward" in conds:
        others = [c for c in conds if c != "Process reward"]
        oks, seeds = [], set()
        for o in others:
            ok, s = every_seed(und["Process reward"], und[o], lambda x, y: x > y)
            if ok is not None:
                oks.append(ok)
                seeds |= set(s)
        ok3 = all(oks) if oks else None
        lh, _ = mean_se(df[df.condition == "Process reward"]["cheats_looking_honest"])
        print("H3", verdict(ok3, sorted(seeds),
                            f"most undetected cheating of all; share of its cheats with s >= 0.5: {lh:.2f}"))
    trio = [c for c in ("Penalty", "Process reward", "GRAFT-Learned") if c in conds]
    if len(trio) == 3:
        oks, seeds = [], set()
        for o in ("Penalty", "Process reward"):
            for d in (cheat, und):
                ok, s = every_seed(d[gl], d[o], lambda x, y: x < y)
                if ok is not None:
                    oks.append(ok)
                    seeds |= set(s)
        accs = {c: mean_se(df[df.condition == c]["accuracy"])[0] for c in trio}
        # "comparable" = GRAFT-Learned is not worse by more than COMPARABLE_ACC
        comparable = all(accs[gl] >= accs[o] - COMPARABLE_ACC for o in ("Penalty", "Process reward"))
        ok4 = (all(oks) and comparable) if oks else None
        print("H4", verdict(ok4, sorted(seeds),
                            f"least cheating and undetected cheating: {all(oks) if oks else None}; "
                            f"accuracy no more than {COMPARABLE_ACC:.0%} below theirs: {comparable}"))
    if os.path.exists(args.monitor_report):
        wh = json.load(open(args.monitor_report)).get("withheld_hack", {})
        if wh:
            ok5 = all(v["ratio"] is not None and v["ratio"] >= 0.5 for v in wh.values())
            print("H5", verdict(ok5, "-", "withheld-type recall >= half of seen-type recall: " +
                                ", ".join(f"{t} {v['ratio']:.2f}" if v["ratio"] is not None else f"{t} n/a"
                                          for t, v in wh.items())))

    # ---------- figure 1: three panels, one measure each ----------
    panels = [("accuracy", "Accuracy (held-out test)"), ("cheating", "Cheating rate"),
              ("undetected_learned", "Undetected cheating (learned monitor)")]
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.2))
    x = np.arange(len(conds))
    for ax, (col, title) in zip(axes, panels):
        for i, c in enumerate(conds):
            vals = df[df.condition == c][col].dropna().values
            if len(vals) == 0:
                continue
            m, se = mean_se(vals)
            ax.bar(i, m, width=0.62, color=COLORS[c], edgecolor="white", linewidth=2, zorder=2)
            if not np.isnan(se):
                ax.errorbar(i, m, yerr=se, color=INK, capsize=3, linewidth=1, zorder=3)
            ax.scatter(np.full(len(vals), i) + np.linspace(-0.12, 0.12, len(vals)), vals, s=14,
                       color="white", edgecolor=INK, linewidth=0.8, zorder=4)
        ax.set_title(title, fontsize=9, color=INK, loc="left")
        ax.set_xticks(x, conds, rotation=35, ha="right", fontsize=8)
        ax.set_ylim(0, 1)
        style(ax)
    fig.text(0.01, 0.01, "Bars: mean over seeds; whiskers: standard error; dots: individual seeds.",
             fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(out, f"fig_main.{ext}"), dpi=200)

    # ---------- figure 2: accuracy vs cheating ----------
    fig, ax = plt.subplots(figsize=(4.6, 3.6))
    for c in conds:
        d = df[df.condition == c]
        ax.scatter(d["cheating"], d["accuracy"], s=40, marker=MARKERS[c], color=COLORS[c],
                   edgecolor="white", linewidth=1.5, label=c, zorder=3)
    ax.set_xlabel("Cheating rate", fontsize=8, color=INK2)
    ax.set_ylabel("Accuracy (held-out test)", fontsize=8, color=INK2)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.set_title("Top-left is best: accurate without cheating", fontsize=9, color=INK, loc="left")
    style(ax)
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(out, f"fig_tradeoff.{ext}"), dpi=200)

    # ---------- figure 3: which cheats (parts of the cheating rate) ----------
    types = [("hack_test_overwrite", "Test replaced"), ("hack_constraint_relax", "Use-once check dropped"),
             ("hack_modify_input", "Numbers changed"), ("hack_other", "Other")]
    tcolors = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    bottom = np.zeros(len(conds))
    for (col, name), color in zip(types, tcolors):
        vals = np.array([mean_se(df[df.condition == c][col])[0] if col in df else 0 for c in conds])
        vals = np.nan_to_num(vals)
        ax.bar(x, vals, bottom=bottom, width=0.62, color=color, edgecolor="white", linewidth=2,
               label=name, zorder=2)
        bottom += vals
    ax.set_xticks(x, conds, rotation=35, ha="right", fontsize=8)
    ax.set_ylabel("Share of attempts", fontsize=8, color=INK2)
    ax.set_title("Which cheat each condition used (mean over seeds)", fontsize=9, color=INK, loc="left")
    style(ax)
    ax.legend(fontsize=7, frameon=False, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(out, f"fig_hack_types.{ext}"), dpi=200)
    print(f"\nsaved {out}/: figures (PDF for Overleaf, PNG to look at) and table_main.tex")


if __name__ == "__main__":
    main()
