## Qualitative Evaluation Plan

### Goals
- Identify task families with low early rewards that improve late.
- Qualitatively assess tool-use behaviors across training steps.
- Produce concrete examples of evolving behavior.

### Step Bands (default)
- Early: steps 1-50
- Mid: steps 200-250
- Late: steps 380-430

### Task Family Identification
- Parse family name from filename pattern: `repo.hash.<family>__id_run.json`.
- Examples: `func_basic`, `func_pm_remove_assign`, `combine_module`, `lm_rewrite`, `pr_<number>`.

### Selection Criteria for 3 Families
- Use `total_reward` (primary) and `multilevel_localization_f1_reward` (secondary).
- Consistently low early: median `total_reward` <= 1.0 in Early band.
- Improved late: median `total_reward` increases by >= 1.0 in Late band.

### Sampling per Family and Band
- 3-5 episodes per band (Early/Mid/Late).
- Prefer unique tasks (different instance IDs) to reduce redundancy.

### Behavioral Dimensions to Evaluate
- Search strategy: `rg`/`find` usage, `-n` flags, repo-global vs file-local search.
- Recovery: response to failed commands, path correction patterns.
- File reading: `wc -l` usage, chunk sizes (`head`/`sed` ranges), targeted reads.
- Efficiency: redundant commands, tool-call count, repeated reads.
- Precision: speed of narrowing to target file/function.

### Outputs
- Table of selected families with early/late reward stats.
- Per-family narrative with 2-3 concrete examples per band.
- Cross-family summary of evolving behaviors.

### Notes
- Thresholds and bands are adjustable if needed.
- Keep examples grounded in command logs and observations.
