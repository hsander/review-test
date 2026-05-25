#!/usr/bin/env python3
"""
Push all benchmark/* branches to GitLab and create MRs targeting main.
Reads titles from golden_comments JSON files.

Usage:
    GITLAB_TOKEN=glpat-... python3 benchmark/scripts/create_mrs.py [--dry-run]
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path
from urllib import request, parse, error as url_error

REPO_ROOT = Path(__file__).parent.parent.parent
GOLDEN_DIR = REPO_ROOT / "benchmark/golden_comments"

GITLAB_TOKEN = os.environ.get("GITLAB_TOKEN", "")
GITLAB_URL = "https://gitlab.com"
PROJECT_ID = "80572030"
REMOTE = "gitlab"
TARGET_BRANCH = "main"

# Mapping: branch prefix -> golden comments file
REPO_MAP = {
    "sentry": {
        "file": "sentry.json",
        "github_base": "https://github.com/getsentry/sentry/pull",
        "pr_id_fn": lambda pr_num: pr_num,
    },
    "cal_dot_com": {
        "file": "cal_dot_com.json",
        "github_base": "https://github.com/calcom/cal.com/pull",
        "pr_id_fn": lambda pr_num: pr_num,
    },
}

DRY_RUN = "--dry-run" in sys.argv


def git(*args) -> str:
    r = subprocess.run(["git"] + list(args), cwd=REPO_ROOT, capture_output=True, text=True)
    return r.stdout.strip()


def gitlab_api(method: str, path: str, data: dict | None = None) -> dict:
    url = f"{GITLAB_URL}/api/v4{path}"
    body = json.dumps(data).encode() if data else None
    req = request.Request(
        url,
        data=body,
        method=method,
        headers={
            "PRIVATE-TOKEN": GITLAB_TOKEN,
            "Content-Type": "application/json",
        },
    )
    try:
        with request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except url_error.HTTPError as e:
        body = e.read().decode()
        print(f"  HTTP {e.code}: {body[:300]}", file=sys.stderr)
        return {}


def load_golden(repo_key: str) -> dict[str, str]:
    """Return {pr_num: pr_title} from golden comments file."""
    path = GOLDEN_DIR / REPO_MAP[repo_key]["file"]
    items = json.loads(path.read_text())
    result = {}
    for item in items:
        url = item.get("original_url") or item.get("url", "")
        pr_num = url.rstrip("/").split("/")[-1]
        if pr_num.isdigit():
            result[pr_num] = item["pr_title"]
    return result


def existing_mrs() -> set[str]:
    """Return set of source_branch names that already have open MRs."""
    page = 1
    branches = set()
    while True:
        mrs = gitlab_api("GET", f"/projects/{PROJECT_ID}/merge_requests?state=opened&per_page=100&page={page}")
        if not mrs or not isinstance(mrs, list):
            break
        for mr in mrs:
            branches.add(mr.get("source_branch", ""))
        if len(mrs) < 100:
            break
        page += 1
    return branches


def main():
    if not GITLAB_TOKEN:
        print("ERROR: set GITLAB_TOKEN env var")
        sys.exit(1)

    # Collect all benchmark branches
    all_branches = [b.strip().lstrip("* ") for b in git("branch").splitlines() if "benchmark/" in b]
    print(f"Found {len(all_branches)} benchmark branches")

    # Push all branches
    prefix = "[DRY RUN] " if DRY_RUN else ""
    print(f"\n{prefix}Pushing {len(all_branches) + 1} refs to {REMOTE}...")
    if not DRY_RUN:
        # Push main first
        r = subprocess.run(["git", "push", REMOTE, "main:main"], cwd=REPO_ROOT, capture_output=True, text=True)
        if r.returncode != 0:
            print(f"  Warning pushing main: {r.stderr.strip()[:200]}")
        else:
            print("  pushed main")

        # Push all benchmark branches in one call
        push_refs = [f"{b}:{b}" for b in all_branches]
        r = subprocess.run(["git", "push", REMOTE, "--force"] + push_refs, cwd=REPO_ROOT, capture_output=True, text=True)
        if r.returncode != 0:
            print(f"  Warning: {r.stderr.strip()[:300]}")
        else:
            print(f"  pushed {len(all_branches)} branches")

    # Load golden titles
    golden_by_repo: dict[str, dict[str, str]] = {}
    for key in REPO_MAP:
        golden_by_repo[key] = load_golden(key)

    # Get already existing MRs to skip
    print("\nChecking existing MRs...")
    if not DRY_RUN:
        skip_branches = existing_mrs()
        print(f"  {len(skip_branches)} MRs already exist, will skip")
    else:
        skip_branches = set()

    # Create MRs
    created = 0
    skipped = 0
    print()
    for branch in sorted(all_branches):
        # benchmark/sentry/pr-93824  ->  repo_key=sentry, pr_num=93824
        parts = branch.split("/")
        if len(parts) < 3:
            continue
        repo_key = parts[1]
        pr_num = parts[2].replace("pr-", "")

        if branch in skip_branches:
            print(f"  skip  {branch} (MR exists)")
            skipped += 1
            continue

        titles = golden_by_repo.get(repo_key, {})
        title = titles.get(pr_num, f"{repo_key} PR #{pr_num}")
        github_url = f"{REPO_MAP[repo_key]['github_base']}/{pr_num}"

        description = (
            f"Benchmark fixture for [{repo_key} PR #{pr_num}]({github_url}).\n\n"
            f"Golden comments: `benchmark/golden_comments/{REPO_MAP[repo_key]['file']}` — PR `{pr_num}`."
        )

        mr_data = {
            "source_branch": branch,
            "target_branch": TARGET_BRANCH,
            "title": f"[benchmark] {title}",
            "description": description,
            "labels": f"benchmark,{repo_key}",
            "remove_source_branch": False,
        }

        print(f"  create {branch}")
        if not DRY_RUN:
            result = gitlab_api("POST", f"/projects/{PROJECT_ID}/merge_requests", mr_data)
            mr_url = result.get("web_url", "")
            if mr_url:
                print(f"    -> {mr_url}")
                created += 1
            else:
                print(f"    -> ERROR: {result}")
            time.sleep(0.3)  # rate limit
        else:
            print(f"    -> [dry run] title: {mr_data['title']}")
            created += 1

    print(f"\nDone: {created} MRs created, {skipped} skipped")


if __name__ == "__main__":
    main()
