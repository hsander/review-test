#!/usr/bin/env python3
"""
Reads benchmark PR diffs, extracts Python/TypeScript files,
creates git branches showing each PR's changes in src/python or src/typescript.

Usage:
    python3 benchmark/scripts/extract_and_branch.py
"""

import os
import re
import subprocess
import sys
from pathlib import Path
from dataclasses import dataclass, field

REPO_ROOT = Path(__file__).parent.parent.parent
DIFFS_DIR = REPO_ROOT / "benchmark/diffs"
SRC_PYTHON = REPO_ROOT / "src/python"
SRC_TS = REPO_ROOT / "src/typescript"

PYTHON_EXTS = {".py"}
TS_EXTS = {".ts", ".tsx"}
SKIP_EXTS = {".md", ".json", ".yaml", ".yml", ".toml", ".cfg", ".ini", ".txt", ".lock", ".sh"}


@dataclass
class FileDiff:
    path: str
    base_content: str
    new_content: str
    is_new_file: bool = False
    is_deleted: bool = False


def src_dir_for(path: str) -> Path | None:
    ext = Path(path).suffix.lower()
    if ext in PYTHON_EXTS:
        return SRC_PYTHON
    if ext in TS_EXTS:
        return SRC_TS
    return None


def parse_unified_diff(diff_text: str) -> list[FileDiff]:
    """Parse a unified diff into FileDiff objects with base and new content."""
    result = []
    sections = re.split(r"^diff --git ", diff_text, flags=re.MULTILINE)

    for section in sections[1:]:
        lines = section.splitlines(keepends=False)
        if not lines:
            continue

        # "a/path/to/file b/path/to/file"
        m = re.match(r"a/(.+?) b/(.+)", lines[0])
        if not m:
            continue
        old_path = m.group(1)
        new_path = m.group(2)

        # Skip non-code files
        if src_dir_for(new_path) is None:
            continue

        is_new_file = any(l.startswith("new file mode") for l in lines[:10])
        is_deleted = any(l.startswith("deleted file mode") for l in lines[:10])

        if is_deleted:
            continue

        # Collect hunks
        base_lines: list[str] = []
        new_lines: list[str] = []
        in_hunk = False

        for line in lines:
            if line.startswith("@@"):
                in_hunk = True
                continue
            if not in_hunk:
                continue
            if line.startswith("-") and not line.startswith("---"):
                base_lines.append(line[1:])
            elif line.startswith("+") and not line.startswith("+++"):
                new_lines.append(line[1:])
            elif not line.startswith("\\"):
                # context line
                base_lines.append(line[1:] if line.startswith(" ") else line)
                new_lines.append(line[1:] if line.startswith(" ") else line)

        result.append(FileDiff(
            path=new_path,
            base_content="\n".join(base_lines),
            new_content="\n".join(new_lines),
            is_new_file=is_new_file,
        ))

    return result


def git(args: list[str], cwd=REPO_ROOT) -> str:
    r = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"  git {' '.join(args)} failed:\n{r.stderr.strip()}", file=sys.stderr)
    return r.stdout.strip()


def write_file(dest: Path, content: str):
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf-8")


def process_repo(repo_name: str, diffs_subdir: str, src_dir: Path):
    diffs_path = DIFFS_DIR / diffs_subdir
    diff_files = sorted(diffs_path.glob("*.diff"))

    if not diff_files:
        print(f"No diffs found in {diffs_path}")
        return

    print(f"\n=== Processing {repo_name} ({len(diff_files)} PRs) ===")

    # Collect all base files across all PRs to write to main
    all_base: dict[str, str] = {}
    pr_file_diffs: dict[str, list[FileDiff]] = {}

    for diff_file in diff_files:
        pr_num = diff_file.stem.replace("pr-", "")
        diffs = parse_unified_diff(diff_file.read_text(encoding="utf-8", errors="replace"))
        code_diffs = [d for d in diffs if src_dir_for(d.path) == src_dir]

        if not code_diffs:
            print(f"  pr-{pr_num}: no relevant code files")
            continue

        print(f"  pr-{pr_num}: {len(code_diffs)} files")
        pr_file_diffs[pr_num] = code_diffs

        for fd in code_diffs:
            # Only write base if we haven't seen a newer version of the file
            if fd.path not in all_base and not fd.is_new_file:
                all_base[fd.path] = fd.base_content

    if not pr_file_diffs:
        print("  No code diffs to process")
        return

    # Write base files to main branch
    print(f"\n  Writing {len(all_base)} base files to src/")
    for rel_path, content in all_base.items():
        dest = src_dir / rel_path
        write_file(dest, content)

    git(["add", str(src_dir)])
    status = git(["status", "--short", str(src_dir)])
    if status:
        git(["commit", "-m", f"benchmark: add {repo_name} base files for {len(pr_file_diffs)} PRs"])
        print(f"  Committed base files")
    else:
        print(f"  Base files unchanged, skipping commit")

    # Create a branch for each PR
    for pr_num, code_diffs in pr_file_diffs.items():
        branch = f"benchmark/{repo_name}/pr-{pr_num}"

        # Delete branch if exists
        git(["branch", "-D", branch])

        git(["checkout", "-b", branch])
        print(f"  branch {branch}")

        for fd in code_diffs:
            dest = src_dir / fd.path
            write_file(dest, fd.new_content)

        git(["add", str(src_dir)])
        status = git(["status", "--short", str(src_dir)])
        if status:
            git(["commit", "-m", f"benchmark({repo_name}): pr-{pr_num} changes\n\nSource: https://github.com/{'getsentry/sentry' if repo_name == 'sentry' else 'calcom/cal.com'}/pull/{pr_num}"])

        git(["checkout", "main"])

    print(f"  Done. Created {len(pr_file_diffs)} branches.")


def main():
    current_branch = git(["branch", "--show-current"])
    if current_branch != "main":
        print(f"ERROR: must be on main branch (currently on {current_branch})")
        sys.exit(1)

    process_repo("sentry", "sentry", SRC_PYTHON)
    process_repo("cal_dot_com", "cal_dot_com", SRC_TS)

    print("\n=== Summary ===")
    branches = [b.strip() for b in git(["branch"]).splitlines() if "benchmark/" in b]
    print(f"Created {len(branches)} branches:")
    for b in branches:
        print(f"  {b}")
    print("\nNext: push branches and create MRs on GitLab")
    print("  git push origin --all")


if __name__ == "__main__":
    main()
