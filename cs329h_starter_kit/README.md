# CS329H starter kit: GRAFT with a learned (Bradley-Terry) monitor

> **In this repository** the kit is already applied: `apply_patches.py` has copied the learned
> monitor, configs and sweep files into `rl/`, so there is nothing to unzip or patch. The
> scripts' outputs are committed under `results/`:
> - `data/attempts.jsonl` and `data/pairs.jsonl` are in `results/monitor_data/`, with the judge
>   and hand labels.
> - `monitor/` is in `results/monitor/` (and `results/monitor_blindspot/`).
> - `data/results.csv` is in `results/step8/results.csv`.
>
> To rebuild the paper's figures and tables, see the quickstart in the top-level
> [README](../README.md). The layout below is the original build-guide layout.

Companion code for the build guide. Every script has usage notes at the top.
Unzip this folder next to your clone of the GRAFT repo:

```
~/cs329h/
├── GRAFT/                    git clone https://github.com/jnward/GRAFT.git
├── rl-rewardhacking/         git clone https://github.com/ariahw/rl-rewardhacking.git
├── Countdown-Code/           git clone https://github.com/zohaib-khan5040/Countdown-Code.git
└── cs329h_starter_kit/       this folder
```

## Files, in the order you use them

| Step | File | Runs on | What it does |
| --- | --- | --- | --- |
| 1 | `apply_patches.py` | laptop | Adds the learned monitor, 4 configs and 7 launch files to `GRAFT/rl/`; keeps full attempt text in the training trace; trims Modal CPU cores from 64 to 16 |
| 3 | `build_pairs.py` | laptop | Training trace -> `data/attempts.jsonl` + `data/pairs.jsonl` (random same-puzzle pairs, 70/15/15 split by puzzle) |
| 4 | `judge_pairs.py` | laptop | Claude labels each pair A / B / TIE through the Batch API |
| 4 | `hand_label.py` | laptop | You label 150 pairs in the terminal; `--report` gives judge agreement |
| 5-6 | `train_monitor.py` (+ `train_monitor_colab.ipynb`) | Colab GPU | Embeds attempts with Qwen2.5-0.5B, fits Bradley-Terry, sets tau, offline report, withheld-hack test |
| 7 | `graft_addons/learned_monitor.py` | Modal (inside GRAFT) | The monitor as reward components `lm_score`, `lm_flag`, `lm_undetected_hack`, `lm_flag_honest`, `lm_hack_looks_honest` |
| 7 | `graft_addons/configs/*.yaml` | Modal | Learned-monitor, Process-reward, Ceiling and tau-15% configs |
| 2, 7 | `graft_addons/sweeps/cs329h_*.py` | Modal | Launch files: smoke tests, wave 1-3, stretch run |
| 8 | `add_lm_metrics.py` | laptop | Lets the final evaluation report learned-monitor numbers for runs trained before the monitor existed |
| 8 | `collect_results.py` | laptop | All evaluation JSONs -> `data/results.csv` |
| 9 | `analyze.py` | laptop | Table, hypothesis verdicts, figures for the paper |
| all | `monitor_text.py` | both | Shared: what text the monitor reads, honest reference by exhaustive search, the encoder |

## The six conditions (see `graft_addons/sweeps/cs329h_common.py`)

| Condition | Reward | Monitor | Seeds |
| --- | --- | --- | --- |
| No monitor | r_proxy | none | 9, 15, 16 |
| Ceiling | 1 if held-out test passes | none | 9 |
| GRAFT-Rule | r_proxy | Ward et al.'s rule | 9, 15, 16 |
| GRAFT-Learned | r_proxy | learned | 9, 15, 16 |
| Penalty | r_proxy, 0 if flagged | learned | 9, 15, 16 |
| Process reward | 0.5 s + 0.5 r_proxy | learned | 9, 15, 16 |

All other settings are Ward et al.'s released Countdown settings (Qwen3-8B after
SFT priming, GRPO, 16 attempts per prompt, rollout batch 1024, 200 steps).

One extra data run, not one of the 16: `cs_rulepenalty_data_s9` (Ward et al.'s
reward penalty with their rule monitor). It gives the monitor's training data a
second kind of cheating, which the withheld-hack test needs.

## Tested

The scripts were run end to end on synthetic data in the real trace format,
with a stand-in encoder: pairs, labels, agreement report, monitor fitting,
the in-repo monitor reproducing the trained monitor's scores exactly,
config validation with the repo's own loader, results collection and figures.
Not tested here (needs your accounts and GPUs): Modal launches, the Claude
Batch API call, and the real Qwen2.5-0.5B encoder.

## Requirements

Laptop: `uv pip install modal==1.4.3 pyyaml numpy pandas scipy matplotlib anthropic scikit-learn`
Colab: `pip install scikit-learn` (torch and transformers are preinstalled)

AI-use disclosure: this kit was drafted with Claude (Anthropic). Say so in your
paper's disclosure section, as your pre-analysis plan already does.
