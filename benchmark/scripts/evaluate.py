#!/usr/bin/env python3
"""
Compare review-engine findings against golden comments using LLM-as-judge.
Computes precision/recall/F1 per model and writes benchmark/results/report.json.

Judge: Kiro Claude Sonnet 4.5 via OpenAI-compatible API (neutral, external model).

Usage:
    python3 benchmark/scripts/evaluate.py \
        --judge-url https://private-router.wbrush.ru/v1 \
        --judge-token sk-... \
        --judge-model kr/claude-sonnet-4.5

    # Or with config:
    python3 benchmark/scripts/evaluate.py --config benchmark/scripts/benchmark_config.json
"""

import argparse
import json
import sys
import time
from pathlib import Path
from urllib import request, error as url_error

REPO_ROOT = Path(__file__).parent.parent.parent
RESULTS_DIR = REPO_ROOT / "benchmark/results"
GOLDEN_DIR = REPO_ROOT / "benchmark/golden_comments"

JUDGE_PROMPT = """\
You are a code review judge. Your task is to determine whether a tool's finding describes the same issue as any of the golden (human-curated) comments for this pull request.

Golden comments (ground truth):
{golden_list}

Tool finding to evaluate:
"{finding}"

Instructions:
- Answer MATCH if the finding describes the same underlying issue as any golden comment (wording can differ).
- Answer NO_MATCH if it does not match any golden comment.
- If MATCH, also provide the index (0-based) of the matched golden comment.

Respond in JSON only:
{{"verdict": "MATCH" | "NO_MATCH", "matched_index": <int or null>, "reason": "<one sentence>"}}
"""


def judge_api(judge_url: str, token: str, model: str, prompt: str, retries: int = 3) -> str:
    url = f"{judge_url}/chat/completions"
    data = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 200,
        "temperature": 0,
    }).encode()
    req = request.Request(url, data=data, method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})

    for attempt in range(retries):
        try:
            # SSE stream — read all chunks
            with request.urlopen(req, timeout=30) as resp:
                raw = resp.read().decode()

            # Try non-streaming first
            try:
                d = json.loads(raw)
                return d["choices"][0]["message"]["content"]
            except Exception:
                pass

            # Parse SSE stream
            content = ""
            for line in raw.splitlines():
                if line.startswith("data: ") and line != "data: [DONE]":
                    chunk = json.loads(line[6:])
                    delta = chunk.get("choices", [{}])[0].get("delta", {})
                    content += delta.get("content", "")
            return content

        except Exception as e:
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise
    return ""


def parse_judge_response(raw: str) -> dict:
    raw = raw.strip()
    # Strip markdown code blocks
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    try:
        return json.loads(raw)
    except Exception:
        if "MATCH" in raw and "NO_MATCH" not in raw:
            return {"verdict": "MATCH", "matched_index": None, "reason": raw[:100]}
        return {"verdict": "NO_MATCH", "matched_index": None, "reason": raw[:100]}


def load_golden() -> dict:
    """Load golden comments keyed by (repo_key, pr_num)."""
    result = {}
    for fname in ["sentry.json", "cal_dot_com.json"]:
        repo_key = fname.replace(".json", "")
        items = json.loads((GOLDEN_DIR / fname).read_text())
        for item in items:
            url = item.get("original_url") or item.get("url", "")
            pr_num = url.rstrip("/").split("/")[-1]
            if pr_num.isdigit():
                result[(repo_key, pr_num)] = item["comments"]
    return result


def evaluate_model(model_name: str, golden: dict, judge_url: str, token: str, judge_model: str) -> dict:
    model_dir = RESULTS_DIR / model_name
    result_files = list(model_dir.glob("*.json"))

    if not result_files:
        return {}

    model_stats = {
        "model": model_name,
        "total_golden": 0,
        "total_findings": 0,
        "tp": 0,
        "fp": 0,
        "fn": 0,
        "precision": 0.0,
        "recall": 0.0,
        "f1": 0.0,
        "by_severity": {},
        "by_repo": {},
        "details": [],
    }

    for result_file in sorted(result_files):
        data = json.loads(result_file.read_text())
        repo_key = data["repo_key"]
        pr_num = data["pr_num"]
        findings = data.get("findings", [])
        golden_comments = golden.get((repo_key, pr_num), [])

        if not golden_comments:
            continue

        print(f"  {repo_key}/pr-{pr_num}: {len(findings)} findings vs {len(golden_comments)} golden")

        matched_golden_indices = set()
        tp = fp = 0
        finding_details = []

        for finding in findings:
            description = (
                finding.get("description") or
                finding.get("title") or
                finding.get("body") or
                str(finding)
            )

            golden_list = "\n".join(
                f"{i}. [{c['severity']}] {c['comment']}"
                for i, c in enumerate(golden_comments)
            )
            prompt = JUDGE_PROMPT.format(
                golden_list=golden_list,
                finding=description[:1000],
            )

            raw_response = judge_api(judge_url, token, judge_model, prompt)
            verdict_data = parse_judge_response(raw_response)
            verdict = verdict_data.get("verdict", "NO_MATCH")

            if verdict == "MATCH":
                idx = verdict_data.get("matched_index")
                if idx is not None and 0 <= idx < len(golden_comments):
                    matched_golden_indices.add(idx)
                tp += 1
            else:
                fp += 1

            finding_details.append({
                "finding": description[:200],
                "verdict": verdict,
                "matched_index": verdict_data.get("matched_index"),
                "reason": verdict_data.get("reason", ""),
            })
            time.sleep(0.1)  # rate limit

        fn = len(golden_comments) - len(matched_golden_indices)

        # Per-severity tracking
        for i, gc in enumerate(golden_comments):
            sev = gc.get("severity", "Unknown")
            if sev not in model_stats["by_severity"]:
                model_stats["by_severity"][sev] = {"golden": 0, "matched": 0}
            model_stats["by_severity"][sev]["golden"] += 1
            if i in matched_golden_indices:
                model_stats["by_severity"][sev]["matched"] += 1

        # Per-repo tracking
        if repo_key not in model_stats["by_repo"]:
            model_stats["by_repo"][repo_key] = {"golden": 0, "tp": 0, "fp": 0, "fn": 0}
        model_stats["by_repo"][repo_key]["golden"] += len(golden_comments)
        model_stats["by_repo"][repo_key]["tp"] += tp
        model_stats["by_repo"][repo_key]["fp"] += fp
        model_stats["by_repo"][repo_key]["fn"] += fn

        model_stats["total_golden"] += len(golden_comments)
        model_stats["total_findings"] += len(findings)
        model_stats["tp"] += tp
        model_stats["fp"] += fp
        model_stats["fn"] += fn

        model_stats["details"].append({
            "repo_key": repo_key,
            "pr_num": pr_num,
            "golden_count": len(golden_comments),
            "findings_count": len(findings),
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "findings": finding_details,
        })

    # Aggregate metrics
    tp, fp, fn = model_stats["tp"], model_stats["fp"], model_stats["fn"]
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
    model_stats["precision"] = round(precision, 3)
    model_stats["recall"] = round(recall, 3)
    model_stats["f1"] = round(f1, 3)

    return model_stats


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", help="Path to benchmark_config.json")
    parser.add_argument("--judge-url", default="https://private-router.wbrush.ru/v1")
    parser.add_argument("--judge-token", default="")
    parser.add_argument("--judge-model", default="kr/claude-sonnet-4.5")
    args = parser.parse_args()

    if args.config:
        cfg = json.loads(Path(args.config).read_text())
        judge_url = cfg.get("judge_url", args.judge_url)
        judge_token = cfg.get("judge_token", args.judge_token)
        judge_model = cfg.get("judge_model", args.judge_model)
    else:
        judge_url = args.judge_url
        judge_token = args.judge_token
        judge_model = args.judge_model

    if not judge_token:
        print("ERROR: provide --judge-token or set judge_token in config")
        sys.exit(1)

    golden = load_golden()
    print(f"Loaded golden for {len(golden)} PRs")

    model_dirs = [d for d in RESULTS_DIR.iterdir() if d.is_dir()]
    if not model_dirs:
        print("No results found in benchmark/results/. Run run_benchmark.py first.")
        sys.exit(1)

    all_results = []
    for model_dir in sorted(model_dirs):
        model_name = model_dir.name
        print(f"\n=== Evaluating model: {model_name} ===")
        stats = evaluate_model(model_name, golden, judge_url, judge_token, judge_model)
        if stats:
            all_results.append(stats)
            print(f"  precision={stats['precision']} recall={stats['recall']} F1={stats['f1']}")

    # Write report
    report = {
        "judge_model": judge_model,
        "evaluated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "models": all_results,
        "leaderboard": sorted(all_results, key=lambda x: x["f1"], reverse=True),
    }
    report_path = RESULTS_DIR / "report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"\nReport written to {report_path}")

    # Print leaderboard
    print("\n=== LEADERBOARD ===")
    print(f"{'Model':<35} {'Precision':>10} {'Recall':>10} {'F1':>8}")
    print("-" * 65)
    for m in report["leaderboard"]:
        print(f"{m['model']:<35} {m['precision']:>10.3f} {m['recall']:>10.3f} {m['f1']:>8.3f}")


if __name__ == "__main__":
    main()
