"""Wave 1 (Step 2): replication + the attempts for the monitor. 4 runs, 4-6 h each.

  - No monitor, seed 9, saving the FULL text of every training attempt at
    each eval (about every 20 steps) (this file is where the monitor's training data comes from)
  - GRAFT-Rule, seed 9 (reproduces Ward et al.)
  - Ceiling, seed 9 (only run of Ceiling; the plan uses 1 seed)
  - Rule-penalty DATA run, seed 9, full attempt log: not one of the 16 runs; it
    supplies a second kind of cheating for the monitor's training data

    python -m modal run --detach tools/modal_train_gr.py::launch_sweep \
        --sweep-module sweeps.cs329h_wave1 --sweep-name cs329h_wave1
"""
from sweeps.cs329h_common import CEILING_ARM, FULL_TRACE, GRAFT_RULE, NO_MONITOR, RULE_PENALTY_DATA, run

runs = [
    run(NO_MONITOR, "nomonitor", 9, **FULL_TRACE),
    run(GRAFT_RULE, "graftrule", 9),
    run(CEILING_ARM, "ceiling", 9),
    run(RULE_PENALTY_DATA, "rulepenalty_data", 9, **FULL_TRACE),
]
