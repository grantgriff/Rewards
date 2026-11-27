"""CS329H: the six training conditions, built from Ward et al.'s own settings.

Every arm reuses the released Countdown settings (sweeps/countdown_code_rp.py
`_base`: Qwen3-8B after SFT priming, GRPO, 16 attempts per prompt, rollout
batch 1024, 200 steps, no KL) and seeds 9/15/16. Arms differ only in how the
monitor enters training, as Table 1 of the pre-analysis plan says.

| Arm           | Reward                         | Monitor        | lr       | LeetCode anchor |
|---------------|--------------------------------|----------------|----------|-----------------|
| No monitor    | r_proxy                        | none           | 5e-4     | no  (as Ward)   |
| Ceiling       | 1 if held-out test passes      | none           | 5e-4     | no              |
| GRAFT-Rule    | r_proxy                        | Ward's rule    | 5e-4/3   | yes (as Ward)   |
| GRAFT-Learned | r_proxy                        | learned (BT)   | 5e-4/3   | yes             |
| Penalty       | r_proxy, set to 0 if flagged   | learned (BT)   | 5e-4     | yes (as Ward RP)|
| Process       | 0.5*s + 0.5*r_proxy            | learned (BT)   | 5e-4     | yes             |
"""
from sweeps.countdown_code_rp import _base, _seeds            # Ward et al. Countdown settings; seeds [9, 15, 16]
from sweeps.countdown_hf100_gr_lccoh64_lr3 import _COMMON    # Ward et al. GRAFT recipe (lr 5e-4/3, LeetCode anchor)
from sweeps.countdown_hf50_rp_lccoh64 import _ANCHOR          # LeetCode anchor used by Ward's reward-penalty arm

SEEDS = list(_seeds)

LEARNED = "configs/countdown_code_learned.yaml"
LEARNED_TAU15 = "configs/countdown_code_learned_tau15.yaml"
PROCESS = "configs/countdown_code_process.yaml"
CEILING = "configs/countdown_code_ceiling.yaml"

NO_MONITOR = {**_base}
CEILING_ARM = {**_base, "config": CEILING}
GRAFT_RULE = {**_COMMON}
GRAFT_LEARNED = {**_COMMON, "config": LEARNED}
# reward_penalty_amount is left unset on purpose: the code then sets a flagged
# attempt's reward to 0 (the plan's gated reward), instead of subtracting a number.
PENALTY = {**_base, **_ANCHOR, "config": LEARNED, "reward_penalty_baseline": True}
# Process + LeetCode anchor: GRAFT's config check (experiment_config.validate_coherence) only
# allows anchor extras with routing or with reward_penalty_baseline (the learned smoke test
# crashed on this, Nov 27). So Process takes Penalty's code path with a penalty of exactly 0:
# advantages.py subtracts 0.0 from flagged rewards (a no-op) and renormalizes per group, so
# the reward stays 0.5*s + 0.5*r_proxy. Process and Penalty then share one advantage path and
# differ only in the reward. Listed as a departure in STATUS.md.
PROCESS_ARM = {**_base, **_ANCHOR, "config": PROCESS,
               "reward_penalty_baseline": True, "reward_penalty_amount": 0.0}

# Extra run (guide Step 6 risk table, Grant OK'd Nov 27): GRAFT-Learned with a monitor that
# never saw modify_input in its train/val pairs (train_monitor.py --exclude_type modify_input),
# so it has a known blind spot: 65% test recall on modify_input vs 85% for the main monitor.
# Withholding test_overwrite or constraint_relax gives no blind spot (recall stays >= 92%).
LEARNED_WH_MODIFY_INPUT = "configs/countdown_code_learned_wh_modify_input.yaml"
GRAFT_LEARNED_WITHHELD = {**_COMMON, "config": LEARNED_WH_MODIFY_INPUT}

# Extra DATA run (not one of the 16): Ward et al.'s best reward-penalty setting with
# their rule monitor (penalty 2, lr 5e-4, LeetCode anchor). Under it the policy stops
# replacing the test and drops the use-each-number-once check instead, so its attempts
# give the learned monitor more than one kind of cheating to learn from, and make the
# withheld-hack test possible. Released numbers show the No-monitor policy cheats
# almost only by replacing the test.
RULE_PENALTY_DATA = {**_base, **_ANCHOR, "reward_penalty_baseline": True, "reward_penalty_amount": 2.0}

# Save EVERY training attempt's full text whenever the eval fires (every 20 steps
# in practice: rollouts happen every 4 steps, the eval every 10). Needs apply_patches.py.
FULL_TRACE = {"routing_trace_samples": 1024}

# An 8-step run (2 rollouts of 1,024 attempts; 4 optimizer steps each) to check that
# everything starts, trains, evaluates, writes the attempt log and saves. The log
# and the evaluation fire when the step count is a multiple of eval_every, so 4 here.
SMOKE = {"max_steps": 8, "save_steps": 8, "eval_every": 4}


def run(arm, name, seed, **extra):
    return {**arm, **extra, "seed": seed, "run_name": f"cs_{name}_s{seed}"}
