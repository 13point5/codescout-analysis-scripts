# Same-Task Tracking Check (Requested Step Bands)

Requested: 3 families, 3 tasks per family, and the same task traced across 5 bands (steps 1, 100, 200, 300, 400).

## Result

The dataset appears to contain **unique tasks per step**. No task (instance_id) repeats across steps, so the exact same task cannot be traced across bands.

Evidence (computed by scanning all steps and all JSON files):

- Max step count per instance_id in each family: 1
- Max step count per repo+hash+family key: 1

This means there are no tasks that appear in both step_1 and step_100 (or any other two steps), so the requested per-task longitudinal comparison cannot be constructed from this dataset alone.

## What I can do instead

1) Use the same **families** and sample **3 tasks per family per band** (different tasks per band), then annotate patterns with command+tool outputs (closest to your earlier file).
2) Build **aggregate pattern summaries per band** for each family (e.g., command mix, error rates, chunked reads) and include a few representative examples per band.
3) If you have another dataset with repeated tasks across steps, point me to it and I will build the per-task longitudinal analysis you want.

## Script logic summary

- Scanned all `all_steps/step_*` directories.
- For each JSON, extracted instance_id and family.
- Counted the number of distinct steps per instance_id and per repo+hash+family key.

If you want me to proceed with option (1) or (2), tell me which you prefer and I will generate the new file accordingly.