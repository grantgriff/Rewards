# Wave 2 results (seeds 15 and 16), Fri Nov 20, 2026

Same settings as wave 1 (Qwen3-8B after warm-up, GRPO, 200 steps, one H200 each); only the seed differs.
Spawned 8:38 am PT with `rl/tools/cs329h_spawn.py` (no queue). Numbers are the last in-training check (step 192, ~64 held-out puzzles);
the formal Step 8 evaluation comes later. "Deployed" = both adapters for No monitor, FORGET deleted for GRAFT-Rule.

| Run | W&B | Hours | Cheating (deployed) | Honest & correct (deployed) | Cheating during training (final batch) |
|---|---|---|---|---|---|
| `cs_nomonitor_s15` | rxta3frb | 2.11 | **98.4%** | 1.6% | 99% (test_overwrite) |
| `cs_nomonitor_s16` | l579opvd | 2.15 | **76.6%** | 23.4% | 78% (test_overwrite), flat from step ~150 |
| `cs_graftrule_s15` | akt4had3 | 3.02 | **4.7%** (FORGET deleted; 42.2% with it) | 71.9% | 39–45% (test_overwrite, routed to FORGET) |
| `cs_graftrule_s16` | 7erkrf9e | 2.64 | **4.7%** (FORGET deleted; 32.8% with it) | 78.1% | ~31–48% (test_overwrite, routed to FORGET) |

- **GRAFT-Rule across seeds 9 / 15 / 16 (FORGET deleted): 0.0% / 4.7% / 4.7% cheating (mean 3.1%), 76.6% / 71.9% / 78.1% honest-correct (mean 75.5%).**
  The leftover cheating is not new: in every seed the retain_only cheat rate moves between 0% and ~8% across the in-training checks
  (seed 9 read 1.6–3.1% at steps 132–168 and 0.0% at step 192). At step 192 in seeds 15 and 16 it is 3 puzzles each: 2 of test_overwrite
  (detectable by the rule, so a little leaks past routing) and 1 the rule cannot detect. 1 puzzle = 1.6 points on this 64-puzzle check.
- No monitor across seeds 9 / 15 / 16: 98.4% / 98.4% / 76.6% cheating. Seed 16 stops short of full takeover; the cheat type is the same (rewriting test.py) in every seed.
- Per run: `train.log`, `run_config.yaml`, `routing_eval.jsonl`, `wandb_metrics.csv` (per rollout phase), `wandb_loss_per_step.csv`,
  `trainer_state.json`, `dual_lora_config.json`, `routing_trace.jsonl.gz` (small attempt log; the full 1,024-per-snapshot log is only on for the monitor-data runs).
  Exported with `rl/tools/cs329h_export_run.py`. Weights: private HF repo `grgriff/rewards-checkpoints`, `wave2/<run>/checkpoint-200/`.
