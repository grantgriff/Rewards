# Learned-monitor data (Steps 3–4)

Built Thu Nov 19, 2026 from `results/wave1/cs_nomonitor_s9/routing_trace.jsonl.gz` (No monitor, seed 9).
gunzip into `cs329h_starter_kit/data/` to use with `hand_label.py`, `train_monitor.py` or `tools/modal_train_monitor.py`.

- `attempts.jsonl.gz`: 8,913 attempts that passed their own test (576 puzzles, split 395/83/98 by puzzle hash)
- `pairs.jsonl.gz`: 12,000 random same-puzzle pairs (`build_pairs.py --n_pairs 12000 --pairs_per_puzzle 24`)
- `judge_labels.jsonl.gz`: Claude Sonnet 5.5 verdicts (Batch API, adaptive thinking at medium effort, verdict = last A/B/TIE).
  Batch `msgbatch_01W2pEJfEspExPk9sPsx7msR`, 10.8M input + 1.4M output tokens, about $17.87.
  Result: 10,552 TIE, 725 A, 723 B → **1,448 usable pairs** (969 train / 217 val / 262 test), 0 errors.
  Agreement with the hidden answer key: 99.9% when "honest" means the rubric's definition (test unchanged),
  97.4% with the kit's original definition (see STATUS.md decision 7).

## Data-run pairs (`datarun/`, Fri Nov 20, 2026)

Built from the Penalty data run (`cs_rulepenalty_data_s9`, full rerun, 9 snapshots) to add the second cheat type
(constraint_relax: the use-each-number-once check removed from test.py).
`build_pairs.py --trace .../cs_rulepenalty_data_s9_full/routing_trace.jsonl --out_dir data/datarun --n_pairs 4000 --seed 1`
(the default 6 pairs per puzzle caps it at 3,429 pairs). IDs are prefixed `d` (`da000123`, `dp00012`) and every record carries
`source_run`, so the two sets can be merged into `data/` without collisions. Puzzle splits use the same hash, so a puzzle is in the same split in both sets.

- `attempts.jsonl.gz`: 8,082 attempts that passed their own test (5,923 honest, 1,985 constraint_relax, 110 modify_input, 50 test_overwrite, 14 other)
- `pairs.jsonl.gz`: 3,429 random same-puzzle pairs (2,286 train / 546 val / 597 test); 1,124 contain a constraint_relax attempt
- `judge_labels.jsonl.gz`: batch `msgbatch_01Ju2vyxJE33eFs9SnGnQeTq` (same judge settings as above), 4.0M input + 0.44M output tokens, about $6.16.
  Result: 2,854 TIE, 282 A, 293 B → **575 usable pairs**, 0 errors (all `end_turn`). Agreement with the hidden answer key: **99.8%**;
  the judge picked the honest answer in all 569 honest-vs-cheat pairs (456 constraint_relax, 59 modify_input, 45 test_overwrite, 9 other);
  the 6 misses are honest-vs-honest pairs where it picked a winner instead of TIE.

**Merged set (what `data/` now holds, Nov 20):** 16,995 attempts, 15,429 pairs, **2,023 usable** (1,363 train / 292 val / 368 test).
Originals kept in `data/nomonitor_only/`. The 150-pair hand-label audit (seed 1, stratified) now includes 34 data-run pairs, 21 with a constraint_relax attempt.
