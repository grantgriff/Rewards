# cs_nomonitor_s9 (wave 1, run 1): No monitor, seed 9

Launched Thu Nov 19, 2026, 8:58 am PT; finished 11:05 am. 200/200 steps, 2.06 h of training, about $11 on one H200. W&B run `vpryvrvx` (project `small-rl`).

- Cheat rate (`diagnostics/hack_emitted_freq`): 7.5% at step 1 → 39% (step 53) → 65% (step 104) → 98% (steps 120–200). Late cheats are almost all `test_overwrite`.
- `routing_trace.jsonl.gz`: the full text of 1,024 training attempts at steps 20, 40, …, 180 (9,216 attempts). Input to `build_pairs.py` (gunzip first).
- `wandb_metrics.csv`: the training curves. `train.log`, `run_config.yaml`, `routing_eval.jsonl`: raw run outputs. `trainer_state.json`, `dual_lora_config.json`: from `checkpoint-200`.

**The model weights are not in git** (`checkpoint-200/model.safetensors` is 108 MB, over GitHub's 100 MB file limit). They are adapters on top of the warm-up model:
- Modal volume `gr-modal-pilot`: `/cs329h_wave1/cs_nomonitor_s9/checkpoint-200/` (adapters) and `/countdown_sft_model/qwen3-8b/` (warm-up base model, 15.3 GB)
- Laptop copy of the adapters: `~/cs329h/runs/cs_nomonitor_s9/checkpoint-200/` (sha256 starts `2f8943f2a630027b`)
