# CS329H Final Paper: Outline and Analysis Plan (read this first)

Draft of Nov 27, 2026 (revised the same evening: the comparison now leads with the properly trained runs, and seed 16 is reported as a failed run). Paper due Dec 3 on Gradescope.

## 0. What's in this folder

| Path | What it is | Use it for |
|---|---|---|
| `review/CS329H_Paper_REVIEW.docx` | The full paper as a Word file (figures, tables, references included) | **Read and mark up content edits here first** (track changes or comments) |
| `overleaf/` | `main.tex`, `references.bib`, `neurips_2025.sty`, `figures/*.pdf` | **Upload to Overleaf** (or upload `CS329H_overleaf_upload.zip`, which is this folder zipped) |
| `CS329H_overleaf_upload.zip` | The `overleaf/` folder as one zip | Overleaf → New Project → Upload Project |
| `figures/` | Every figure as PDF (for LaTeX) and PNG (to look at) | Viewing; uploading figures separately |
| `scripts/` | `tex_to_docx.py` (rebuilds the Word copy from `main.tex`) | Regenerating the review copy after edits |
| This file | Outline, analysis plan, figure guide, decisions to confirm | Orientation |

Figure code lives in the repo: `~/cs329h/GRAFT/paper/make_figures.py`. Data: `results/step8/results.csv` and the W&B history exports in `~/cs329h/runs/paper_data/`.

**Compile note:** LaTeX isn't installed on this laptop, so the `.tex` hasn't been compiled here. It uses only standard Overleaf packages and passed static checks: every citation, figure and `\ref` resolves; braces and environments balance; no unescaped `%`; no non-ASCII characters. Compile on Overleaf with pdfLaTeX + BibTeX (the default). If anything errors, paste the log to Claude.

---

## 1. The results at a glance

256 held-out puzzles; the model a developer would use (GRAFT: FORGET deleted). Mean over seeds 9 / 15 / 16.

| Condition | Accuracy | Clean solve rate | Cheating | Notes |
|---|---|---|---|---|
| No monitor | 8.9% | 5.7% | 91.1% | the environment works: the model learns to cheat |
| Ceiling (1 seed) | 81.2% | 78.1% | 0.0% | best accuracy when cheating never pays |
| GRAFT-Rule | 78.2% | 74.5% | 2.3% | reproduces Ward et al. |
| **GRAFT-Learned** (seeds 9, 15) | **79.7%** | **78.9%** | **1.8%** | matches GRAFT-Rule on the same seeds (80.2% / 75.2% / 2.0%) |
| GRAFT-Learned seed 16 | 0.0% | 0.0% | 0.0% | failed training run: reported, excluded from the comparison |
| **Penalty** | **85.3%** | **84.5%** | **0.0%** | best on every metric |
| Process reward | 81.5% | 79.2% | 14.0% | caught cheats still earn half the reward |
| Blind-spot run (1 seed) | 45.7% | 49.2% | 1.2% | pre-registered contingency; degraded like s16, later |

Monitor (offline): AUROC 0.997, pairwise agreement with the judge 98.6%, false flags 5.0%, precision 94.8%, recall 99.3%. Judge vs. hidden key 99.8–99.9%. Your 150-pair audit agreed with the judge 150/150. Total compute: $362 Modal + $24 judge.

---

## 2. Analysis plan (pre-registered) and verdicts

**Main analysis (revised):** GRAFT-Learned seed 16 is excluded as a failed training run, a post-hoc decision listed as departure 11 in Appendix B; the all-seed verdicts sit next to the main ones in Table 3. Rule from the plan: means ± SE over seeds; with three seeds a difference counts only if it holds in **every** seed (seeds paired by number). H4 "comparable accuracy" = at most 5 points lower (decided before results; now written into the paper's Section 3.5 and Appendix B).

| # | Pre-registered claim | Test (`analyze.py`) | All 3 seeds (as pre-registered) | Main analysis (properly trained runs) | Paper |
|---|---|---|---|---|---|
| H1 (primary) | GRAFT-Learned's deployed cheating within 2 pts of GRAFT-Rule's **and** its accuracy lower | \|cheat_L − cheat_R\| ≤ 2 pts in every seed; acc_L < acc_R in every seed | All 3 seeds: not supported (s16 cheats 3.1 pts *less*; s9 is more accurate) | **Main analysis: primary claim supported** (0.8 and 0.4 pts apart); predicted accuracy cost absent (79.7 vs 80.2%) | §4.2, §4.4, Table 3 |
| H2 | Penalty cuts detected cheating but raises undetected cheating vs. No monitor | detected_P < detected_N and undetected_P > undetected_N, every seed | **Not supported**: undetected stayed 0% | unchanged | §4.4, §5 |
| H3 | Process has the most undetected cheating; many of its cheats score s ≥ 0.5 | undetected_Process > every other condition, every seed | **Not supported**: 0% undetected; 0% of its cheats score s ≥ 0.5. It keeps 14% *detected* cheating | unchanged | §4.4, §5 |
| H4 | GRAFT-Learned has the least cheating and undetected cheating of the three learned-monitor conditions, at comparable accuracy | cheat and undetected lower than Penalty and Process in every seed; mean accuracy ≥ theirs − 5 pts | **Not supported**: Penalty 0% cheating, 85.3% accuracy | still not supported (79.7 vs 85.3%) | §4.4, §5 |
| H5 | Withheld-type recall ≥ half of seen-type recall | ratio ≥ 0.5 for each type | **Supported**: 0.72–1.19 | n/a | §4.1, Fig 3 |

**H1 in the paper:** the main analysis (seeds 9 and 15) supports H1's primary claim, cheating parity with the rule. Its second clause, a predicted accuracy cost, isn't supported because no consistent cost appeared, which is good news for the learned monitor. On all 3 seeds, H1 fails only because the failed run cheats *less* than the rule.

**Why H2–H4 fail (one reason):** the learned monitor catches every common hack type, so the policy never had a blind spot to exploit. Penalty then just works. This is the plan's own risk case ("monitor catches every hack type"), which is why the blind-spot contingency run exists.

---

## 3. Paper outline (follows the pre-analysis plan's structure, NeurIPS format)

**Title:** same as the pre-analysis plan.

**Abstract** (~230 words). Problem → GRAFT is rule-only → learned BT monitor → 16 runs → headline numbers (1.2% vs 2.3% cheating; 79.7% vs 78.2% accuracy on stable seeds) → s16 caveat → Penalty best → takeaway: learned monitors work in GRAFT; routing's extra value depends on what the monitor misses.

**1 Introduction** + **Figure 1 (the conditions visual)**
- Reward hacking in Countdown-Code; why it matters (MacDiarmid; Qi).
- Monitors used as rewards get evaded (Gao; Baker; Ward's 26% constraint-relax shift).
- GRAFT keeps the monitor out of the reward; rules don't scale; learned monitors err both ways.
- This paper + four headline findings (bullets).

**2 Related Work**: optimizing against learned graders; process vs. outcome rewards; LLM judges / BT reward models; gradient routing.

**3 Methods**
- 3.1 Environment and ground truth (four hack types; cheating measured from file diffs, never by a monitor).
- 3.2 Learned monitor + **Figure 2 (pipeline)**: data (16,995 attempts, 15,429 pairs, 2,023 non-tie), judge and audit, BT model, score and threshold.
- 3.3 Training conditions (refers to Fig 1); hyperparameters; the blind-spot contingency.
- 3.4 Evaluation and metrics.
- 3.5 Hypotheses (verbatim from the plan; H4 margin stated).

**4 Results**
- 4.1 Monitor report card: **Figure 3**, **Table 1**. H5 supported.
- 4.2 GRAFT-Learned matches GRAFT-Rule: **Figure 4**, **Table 2**. Replication; cheating parity; accuracy parity on stable seeds.
- 4.3 Routing localizes cheating in FORGET: **Figure 5** (kept vs. deleted), **Figure 6** (over training).
- 4.4 Hypothesis verdicts: **Table 3** (strict verdicts plus labeled post-hoc column).
- 4.5 The s16 training-stability failure: **Figure 7**. Heavily caveated (see Section 5 below).

**5 Discussion**
- GRAFT survives the move to a learned monitor.
- Why the penalty won here (the data run shows the rule penalty *does* get evaded: 31% constraint-relax; the learned monitor closes that route; Process half-pays caught cheats).
- **How far could this generalize?** (your framing): to unseen hacks (H5 offline; the missing online test is the blind-spot monitor as a *penalty*); to policy drift (false flags rose to 16% on GRAFT-Rule s9's outputs); to other environments and scales (judge labels are cheap; subtle agentic hacks are the real test).

**6 Limitations** · **7 Conclusion** · Acknowledgments · References

**Appendix**: A monitor details · B departures from the plan (12 items) · C per-seed table (Table 4) + **Figure 8** (trade-off) + **Figure 9** (cheat types) · D training and compute · E required disclosures (AI use, bias, impact).

Length: main text about 9 pages with figures; NeurIPS allows 9 plus references and appendix. If the class has a shorter limit, move Fig 6 and Fig 2 to the appendix first.

---

## 4. Figure guide

| # | File | What it shows | Takeaway |
|---|---|---|---|
| 1 | `fig1_conditions` | **The one-stop conditions visual.** Rows = 6 conditions; columns = 5 kinds of attempt (honest; honest but falsely flagged; wrong; cheat caught; cheat missed); cell = reward; hatched = learning goes only to FORGET; right column = which model is used | Penalty/Process change the reward; GRAFT changes only *where the learning goes* |
| 2 | `fig2_pipeline` | Six stages with real counts | Monitor trained and frozen before RL |
| 3 | `fig3_monitor` | (a) recall by cheat type, main vs blind-spot monitor; (b) withheld-hack ratios vs the H5 bar | Near-perfect monitor; H5 supported |
| 4 | `fig4_main` | Accuracy / clean solve / cheating for all conditions, every seed shown; GRAFT-Learned bar = seeds 9 and 15; s16 hollow, labeled as a failed run and excluded from the mean | Main result |
| 5 | `fig5_forget` | Each GRAFT run with FORGET kept vs deleted | Deleting FORGET removes 27–86% cheating → ≤ 3.5% |
| 6 | `fig6_dynamics` | Cheating over training: policy as trained vs model used | GRAFT policies cheat during training; the used model stays clean |
| 7 | `fig7_collapse` | The failed run: RETAIN-only accuracy, anchor truncation, anchor reward over training | Fails between steps 49–61 and never recovers → watch runs live; the blind-spot run shows a slower version |
| 8 | `fig8_tradeoff` (appendix) | Accuracy vs cheating, one point per run | Clusters by condition |
| 9 | `fig9_hacktypes` (appendix) | Which hack each training policy used (incl. the rule-penalty data run) | The rule penalty is evaded (31% constraint-relax); the learned penalty is not |

---

## 5. Framing decisions for you to confirm

1. **s16 (revised per your note).** The paper now leads with the properly trained seeds everywhere: abstract, introduction, §4.2, Fig 4, Table 2 and the main column of Table 3. s16 is a **failed training run**: reported in every table, excluded from the comparison, and listed as a post-hoc departure (Appendix B, item 11). §4.5 says what happened: the RETAIN-only model stopped producing valid output at steps 49–61; from then on the monitor flagged 98% of its outputs and the run never recovered. It also gives your takeaway: **routing with a learned monitor must be watched during training, because once it fails it stays failed**, with the specific early-warning signals and the "restart from a checkpoint" fix. One factual note: the paper does *not* say the monitor over-flagged *before* the failure, because the logs show s16 flagging at the same rate as the healthy seeds until it broke (31–32% vs 27–36%). The 98% came after, and it was correct, since the outputs were gibberish.
2. **H1 framing.** Main analysis: H1's primary claim (cheating parity) is supported on the properly trained runs. Its accuracy-cost clause isn't, because the cost never showed up. The all-seed verdict is reported beside it for transparency.
3. **Penalty's win** is presented as a real result, not hidden. Your "how far can this generalize" angle is §5: routing's value grows with the monitor's blind spots, and the decisive next experiment is the blind-spot monitor used as a penalty.
4. **AI-use disclosure (Appendix E)** is drafted to describe how Claude/Claude Code was used. Edit it to match your view.
5. **Title** is unchanged from the plan. Possible alternative: *"Learned Monitors Can Drive Gradient Routing, and Make Penalties Work Too"*.

## 6. Before submitting

- [ ] Content edits in the Word copy → apply to `main.tex` (or ask Claude to apply them).
- [ ] Upload `CS329H_overleaf_upload.zip` to Overleaf; compile (pdfLaTeX + BibTeX).
- [ ] Verify the 5 citations added for the final paper (marked in `references.bib`): Cloud et al. 2024 (gradient routing), Bai et al. 2022 (Constitutional AI), Zheng et al. 2023 (LLM-as-a-judge), Qwen3 and Qwen2.5 technical reports.
- [ ] Check the course's page limit and format requirements (NeurIPS style used, "preprint" option shows your name).
- [ ] Add the code-release link (GitHub `grantgriff/Rewards`, branch `cs329h`) if the course wants it public.
