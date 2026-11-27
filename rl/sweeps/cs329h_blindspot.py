"""CS329H extra run (guide Step 6 risk table; Grant OK'd Nov 27): GRAFT-Learned with the
BLIND-SPOT MONITOR, i.e. the learned monitor trained without any modify_input pairs
(/output/cs329h_monitor_wh_modify_input; report in results/monitor_blindspot/).
All 9 wave 3 runs use the MAIN MONITOR (/output/cs329h_monitor); only this run uses the
blind-spot one. One seed (9).

    python tools/cs329h_spawn.py --sweep-module sweeps.cs329h_blindspot --sweep-name cs329h_blindspot
"""
from sweeps.cs329h_common import GRAFT_LEARNED_WITHHELD, SMOKE, run

runs = [run(GRAFT_LEARNED_WITHHELD, "graftlearned_blindspot", 9)]
smoke_runs = [run(GRAFT_LEARNED_WITHHELD, "smoke_graftlearned_blindspot", 9, **SMOKE)]
