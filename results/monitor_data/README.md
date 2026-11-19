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
