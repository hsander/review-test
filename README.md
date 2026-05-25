# review-test

Benchmark fixture repository for evaluating LLM code review quality.

Contains real-world code changes from open-source projects (Python/TypeScript) with curated golden comments as ground truth.

## Structure

```
src/
  python/     — Python files from Sentry PRs
  typescript/ — TypeScript files from Cal.com PRs

benchmark/
  golden_comments/
    sentry.json       — 10 PRs, ~30 golden issues (Python)
    cal_dot_com.json  — 10 PRs, ~40 golden issues (TypeScript)
  diffs/              — Raw GitHub PR diffs
  scripts/
    judge_job.py               — Fetch completed job, judge vs golden, update report
    run_benchmark.py           — Submit all MRs to review-engine automatically
    evaluate.py                — Batch evaluation of saved results
    extract_and_branch.py      — Recreate branches from diffs
    create_mrs.py              — Create GitLab MRs from branches
    benchmark_config.example.json
  results/            — Evaluation results (gitignored)
```

## MR Map

| MR | Language | Source |
|---|---|---|
| !2–!11 | TypeScript | github.com/calcom/cal.com |
| !12–!19 | Python | github.com/getsentry/sentry |

## Running evaluation

After running a MR through review-engine, evaluate with:

```bash
python3 benchmark/scripts/judge_job.py \
  --job-id <mongo_job_id> \
  --mr-key sentry/pr-93824 \
  --model-name <model-name> \
  --engine-url http://localhost:3000 \
  --engine-token <AUTOMATION_TOKEN> \
  --judge-token <KIRO_TOKEN>
```

Results accumulate in `benchmark/results/report.json`.

Copy `benchmark/scripts/benchmark_config.example.json` → `benchmark/scripts/benchmark_config.json` and fill in tokens/model IDs to use `--config` shorthand.
