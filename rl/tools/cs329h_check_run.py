"""Progress snapshot of one CS329H RL run from W&B (project small-rl).

    ~/cs329h/.wandb-venv/bin/python ~/cs329h/check_run.py cs_nomonitor_s9 [--rate 5.0]

Prints state, step out of 200, runtime, an estimated cost, and a trend table of
loss / reward / honest-correct rate / cheat rate / completion length.
"""
import argparse
import math

import wandb

KEYS = {
    "loss": "train/loss",
    "reward": "reward/combined_mean",
    "proxy_pass": "reward/raw_countdown_proxy_from_all",
    "true_correct": "reward/raw_countdown_true_from_all",
    "hack": "diagnostics/hack_emitted_freq",
    "len": "diagnostics/completions_mean_length",
    "step_s": "timing/full_step_s",
}

ap = argparse.ArgumentParser()
ap.add_argument("name")
ap.add_argument("--rate", type=float, default=5.0, help="$ per H200-hour incl. CPU")
ap.add_argument("--max_steps", type=int, default=200)
a = ap.parse_args()

api = wandb.Api(timeout=60)
runs = [r for r in api.runs(f"{api.default_entity}/small-rl", order="-created_at", per_page=20)
        if r.name == a.name]
if not runs:
    print(f"no W&B run named {a.name} yet")
    raise SystemExit(0)
r = runs[0]
h = r.history(samples=2000, keys=None, pandas=True)
if h is None or len(h) == 0:
    print(f"run {r.name} ({r.id}) state={r.state}: registered, no steps logged yet (loading model)")
    raise SystemExit(0)
step_col = "train/global_step" if "train/global_step" in h else "_step"
runtime_h = (r.summary.get("_runtime") or 0) / 3600
startup_h = 0.1  # container start, model + vLLM load
step = int(h[step_col].dropna().max()) if step_col in h and h[step_col].notna().any() else 0
print(f"run {r.name} ({r.id}) state={r.state} url={r.url}")
print(f"step {step}/{a.max_steps} ({100*step/a.max_steps:.0f}%)  runtime {runtime_h:.2f} h  "
      f"est. cost so far ${a.rate*(runtime_h+startup_h):.1f}")
if step > 0:
    per_step_h = runtime_h / step
    left_h = per_step_h * (a.max_steps - step)
    print(f"~{per_step_h*3600:.0f} s/step -> ~{left_h:.1f} h left, "
          f"est. total ${a.rate*(runtime_h+left_h+startup_h):.1f}")

cols = [c for c in KEYS.values() if c in h]
t = h[[step_col] + cols].groupby(step_col).last().reset_index()
t.columns = ["step"] + [k for k, v in KEYS.items() if v in cols]
# One row per rollout phase (4 optimizer steps share one batch of 1,024 attempts):
# rollout metrics come from the phase's first step, loss is the phase mean.
t["phase"] = ((t["step"] - 1) // 4).astype(int)
agg = {c: "first" for c in t.columns if c not in ("phase", "step", "loss", "step_s")}
agg.update({"step": "max", **({"loss": "mean"} if "loss" in t else {}), **({"step_s": "sum"} if "step_s" in t else {})})
t = t.groupby("phase").agg(agg).reset_index(drop=True)
t = t[["step"] + [c for c in ("loss", "reward", "true_correct", "hack", "len", "step_s") if c in t]]
if len(t) > 14:
    idx = sorted(set([0] + [round(i * (len(t) - 1) / 13) for i in range(14)]))
    t = t.iloc[idx]
nan = lambda x: x is None or (isinstance(x, float) and math.isnan(x))
f3 = lambda x: "" if nan(x) else f"{x:.3f}"
f0 = lambda x: "" if nan(x) else f"{x:.0f}"
fmt = {"loss": f3, "reward": f3, "true_correct": f3, "hack": f3, "len": f0, "step_s": f0, "step": f0}
print("(one row per rollout phase of 4 steps; step = last step of the phase; step_s = phase time)")
print(t.to_string(index=False, formatters={k: v for k, v in fmt.items() if k in t.columns}))
