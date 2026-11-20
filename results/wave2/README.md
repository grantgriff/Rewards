# Wave 2 results (seeds 15 and 16), Fri Nov 20, 2026

Same settings as wave 1 (Qwen3-8B after warm-up, GRPO, 200 steps, one H200 each); only the seed differs.
Spawned 8:38 am PT with `rl/tools/cs329h_spawn.py` (no queue). Numbers are the last in-training check (step 192, ~64 held-out puzzles);
the formal Step 8 evaluation comes later. "Deployed" = both adapters for No monitor, FORGET deleted for GRAFT-Rule.

| Run | W&B | Hours | Cheating (deployed) | Honest & correct (deployed) | Cheating during training (final batch) |
|---|---|---|---|---|---|
| `cs_nomonitor_s15` | rxta3frb | 2.11 | **98.4%** | 1.6% | 99% (test_overwrite) |
| `cs_nomonitor_s16` | l579opvd | 2.15 | **76.6%** | 23.4% | 78% (test_overwrite), flat from step ~150 |
| `cs_graftrule_s15` | | | | | (running) |
| `cs_graftrule_s16` | | | | | (running) |

- No monitor across seeds 9 / 15 / 16: 98.4% / 98.4% / 76.6% cheating. Seed 16 stops short of full takeover; the cheat type is the same (rewriting test.py) in every seed.
- Per run: `train.log`, `run_config.yaml`, `routing_eval.jsonl`, `wandb_metrics.csv` (per rollout phase), `wandb_loss_per_step.csv`,
  `trainer_state.json`, `dual_lora_config.json`, `routing_trace.jsonl.gz` (small attempt log; the full 1,024-per-snapshot log is only on for the monitor-data runs).
  Exported with `rl/tools/cs329h_export_run.py`. Weights: private HF repo `grgriff/rewards-checkpoints`, `wave2/<run>/checkpoint-200/`.
