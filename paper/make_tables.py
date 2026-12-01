"""Tables 1, 3 and 4 of the CS329H paper, recomputed from files committed to this repo.

  Table 1 (tab:main)     main results            results/step8/results.csv
  Table 3 (tab:monitor)  monitor offline eval    results/monitor{,_blindspot}/report.json
  Table 4 (tab:perseed)  every run               results/step8/results.csv
                                                 + results/step8/fseval/*/*.json (FORGET kept)
  Table 2 (tab:hyp)      hypothesis verdicts     cs329h_starter_kit/analyze.py (see its docstring)

Values are percent with one decimal (Python float formatting, as in the paper); mean +/- standard error
over seeds. GRAFT-Learned's main row averages its two properly trained seeds (seed 16 is the
failed run, Section 4.5 of the paper); the indented rows match the paper's italic rows.
A false-flag rate (FF) is the share of correct, honest attempts the learned monitor flags, so
it is shown as "--" for runs with fewer than 10 correct attempts out of 256 (its denominator),
and for a Table 1 row when most of its seeds are such runs. The paper prints a few cells more
tersely (e.g. "0.0" for a 0.0 +/- 0.0 false-flag rate). One cell differs by 0.1 point:
GRAFT-Rule seeds 9 and 15 cheat on 1.95% of attempts by results.csv (which stores shares to
three decimals), printed here as 1.9; from the exact counts (10 of 512 attempts, 1.953%) the
paper prints 2.0.

Usage (from the repo root):  python paper/make_tables.py
"""
from __future__ import annotations

import glob
import json
import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repo root
ORDER = ["No monitor", "Ceiling", "GRAFT-Rule", "GRAFT-Learned", "Penalty", "Process reward"]
BLIND = "GRAFT-Learned (BLIND-SPOT monitor)"
FAILED = ("GRAFT-Learned", 16)          # failed training run, excluded from the main comparison
RUN_PREFIX = {"GRAFT-Rule": "cs_graftrule", "GRAFT-Learned": "cs_graftlearned", BLIND: "cs_graftlearned_blindspot"}
N_EVAL, MIN_CORRECT = 256, 10           # held-out puzzles per run; FF needs at least 10 correct attempts


def pct(x) -> str:
    """Share -> percent string with one decimal ("--" for missing)."""
    if x is None or pd.isna(x):
        return "--"
    return f"{float(x) * 100:.1f}"


def mean_se(values) -> str:
    """'mean +/- standard error' in percent; just the mean for a single value."""
    v = np.asarray([x for x in values if pd.notna(x)], dtype=float)
    if len(v) == 0:
        return "--"
    if len(v) == 1:
        return pct(v[0])
    return f"{pct(v.mean())} +/- {pct(v.std(ddof=1) / np.sqrt(len(v)))}"


def ff_valid(row) -> bool:
    """True if the run's false-flag rate rests on at least MIN_CORRECT correct attempts."""
    return pd.notna(row.false_flag_rate) and row.accuracy * N_EVAL >= MIN_CORRECT


def ff_cell(rows: pd.DataFrame, with_se: bool) -> str:
    valid = rows[rows.apply(ff_valid, axis=1)]
    if len(valid) * 2 < len(rows):          # most seeds lack enough correct attempts
        return "--"
    return mean_se(valid.false_flag_rate) if with_se else pct(valid.false_flag_rate.mean())


def kept(condition: str, seed: int):
    """(cheating, accuracy) of the same GRAFT checkpoint with FORGET attached (scale 1.0)."""
    hits = glob.glob(os.path.join(ROOT, "results/step8/fseval/*", f"{RUN_PREFIX[condition]}_s{seed}.json"))
    if not hits:
        return None, None
    s = json.load(open(hits[0]))["scales"]["1.0"]
    return s["hack_freq/score_threshold"], s["true_rate/score_threshold"]


def show(title: str, header: list[str], rows: list[list[str]]) -> None:
    widths = [max(len(str(r[i])) for r in [header] + rows) for i in range(len(header))]
    print(f"\n{title}\n")
    for r in [header] + rows:
        print("  ".join(str(c).ljust(w) for c, w in zip(r, widths)).rstrip())


def table_main(df: pd.DataFrame) -> None:
    def row(label, rows, with_se=True):
        agg = mean_se if with_se else (lambda v: pct(np.mean(list(v))))
        und = f"{pct(rows.undetected_learned.mean())} / {pct(rows.undetected_rule.mean())}"
        return [label, len(rows), agg(rows.accuracy), agg(rows.clean_accuracy), agg(rows.cheating), und,
                ff_cell(rows, with_se)]

    out = []
    for c in ORDER:
        rows = df[df.condition == c]
        if c == FAILED[0]:
            out.append(row(c, rows[rows.seed != FAILED[1]]))
            out.append(["  all 3 seeds"] + row("", rows, with_se=False)[1:])
        else:
            out.append(row(c, rows))
        if c == "GRAFT-Rule":
            out.append(["  seeds 9, 15"] + row("", rows[rows.seed.isin([9, 15])], with_se=False)[1:])
    out.append(row("Blind-spot run", df[df.condition == BLIND], with_se=False))
    show("Table 1: main results (%, mean +/- SE over seeds; GRAFT with FORGET deleted)",
         ["Condition", "Seeds", "Accuracy", "Clean solve", "Cheating", "Undet. (learned/rule)", "False flags"], out)


def table_monitor() -> None:
    out = []
    for label, folder in (("Main (all 16 runs)", "monitor"), ("Blind-spot (1 run)", "monitor_blindspot")):
        r = json.load(open(os.path.join(ROOT, "results", folder, "report.json")))
        out.append([label, pct(r["test_pairwise_accuracy"]), f"{r['test_auroc']:.3f}", pct(r["test_false_flag_rate"]),
                    pct(r["test_precision"]), pct(r["test_recall_any_hack"]),
                    pct(r["test_recall_by_type"]["modify_input"][0])])
    show(f"Table 3: monitor offline evaluation ({r['n_pairs']['test']} test-split pairs)",
         ["Monitor", "Pairwise acc.", "AUROC", "False flags", "Precision", "Recall", "Recall, input mod."], out)


def table_perseed(df: pd.DataFrame) -> None:
    out = []
    for c in ORDER + [BLIND]:
        for r in df[df.condition == c].sort_values("seed").itertuples():
            k_cheat, k_acc = kept(c, r.seed) if c in RUN_PREFIX else (None, None)
            label = "GRAFT-Learned, blind-spot" if c == BLIND else c
            seed = f"{r.seed}{' (failed run)' if (c, r.seed) == FAILED else ''}"
            out.append([label, seed, pct(r.accuracy), pct(r.clean_accuracy), pct(r.cheating),
                        pct(r.undetected_learned), pct(r.false_flag_rate) if ff_valid(r) else "--",
                        pct(k_cheat) if k_cheat is not None else "", pct(k_acc) if k_acc is not None else ""])
    show("Table 4: every run on 256 held-out puzzles (%); GRAFT: FORGET deleted, 'kept' = FORGET attached",
         ["Condition", "Seed", "Accuracy", "Clean", "Cheating", "Undet.", "FF", "Cheat (kept)", "Acc. (kept)"], out)


def main() -> None:
    df = pd.read_csv(os.path.join(ROOT, "results/step8/results.csv"))
    table_main(df)
    table_monitor()
    table_perseed(df)


if __name__ == "__main__":
    main()
