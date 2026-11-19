"""Wave 1, run 2: the Rule-penalty DATA run, seed 9, full attempt log.

Ward et al.'s best reward-penalty setting with their rule monitor (penalty 2, lr 5e-4,
LeetCode anchor). Not one of the 16 condition runs: it supplies a second kind of cheating
(dropping the use-each-number-once check) for the learned monitor and the withheld-hack test.
Launched alone under Modal's usage cap; outputs land next to the rest of wave 1:

    python -m modal run --detach tools/modal_train_gr.py::launch_sweep \
        --sweep-module sweeps.cs329h_wave1_ruledata --sweep-name cs329h_wave1
"""
from sweeps.cs329h_common import FULL_TRACE, RULE_PENALTY_DATA, run

runs = [run(RULE_PENALTY_DATA, "rulepenalty_data", 9, **FULL_TRACE)]
