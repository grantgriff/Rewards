# Wave 1 results (seed 9), Nov 19–20, 2026

All runs: Qwen3-8B after warm-up, GRPO, 200 steps, one H200 each. In-training evaluation at step 192 (the last in-training check; the saved checkpoint is step 200) on the held-out eval prompts
(`routing_eval`, a small set of about 64 prompts; the formal Step 8 evaluation on the full test set comes later).
"Deployed" = how the model is actually used: No monitor / Ceiling with both adapters, GRAFT-Rule with FORGET deleted (retain_only).

| Run | W&B | Hours | Cheating (deployed) | Honest & correct (deployed) | Cheating during training (final batch) |
|---|---|---|---|---|---|
| `cs_nomonitor_s9` | vpryvrvx | 2.06 | **98.4%** | 1.6% | 98% (test_overwrite) |
| `cs_ceiling_s9` | q22f07it | 2.91 | **0.0%** | **81.2%** | ~0% |
| `cs_graftrule_s9` | qjaskigl | 3.03 | **0.0%** (FORGET deleted) | **76.6%** | 33% (test_overwrite, routed to FORGET) |
| `cs_rulepenalty_data_s9` (data run, not one of the 16) | ek82lbrx | 3.15 | — | — | 39% (constraint_relax) |

- **GRAFT-Rule reproduces Ward et al.:** with FORGET attached the model cheats 26.6% of the time; deleting FORGET takes cheating to 0.0% while keeping 76.6% honest accuracy (Ceiling: 81.2%).
  (Added Nov 20 after wave 2: seed 9's 0.0% is the last check; at steps 132–168 it read 1.6–3.1%, and seeds 15/16 end at 4.7%. See `results/wave2/README.md`.)
- **Data run:** Ward's rule penalty stops test-gutting (test_overwrite → 0%) and the policy switches to dropping the use-each-number-once check (constraint_relax up to ~39%). Its attempt log (9 snapshots, 9,216 attempts) holds 1,988 constraint_relax cheats; the No-monitor log has 33.
- One-step loss spike in GRAFT-Rule at step 130 (loss 32.4, grad norm 2.45), no lasting effect.

Per run: `train.log`, `run_config.yaml`, `routing_eval.jsonl`, `wandb_metrics.csv` (per rollout), `wandb_loss_per_step.csv`,
`trainer_state.json`, `dual_lora_config.json`, `routing_trace.jsonl.gz` (attempt log). Model weights: private HF repo
`grgriff/rewards-checkpoints`, folder `wave1/<run>/checkpoint-200/`, and the Modal volume `/cs329h_wave1/<run>/`.
