#!/usr/bin/env python3
"""CIVID safe branch publisher.

Builds derived artefacts after validation. Publishing is restricted to the
current non-default feature branch and to generated output directories.
Source datasets and review queues are never staged by this script.

Usage:
  python scripts/github_autopush.py          # validate/build/report only
  python scripts/github_autopush.py --push   # commit generated artefacts to current feature branch
"""
from __future__ import annotations

import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
GIT = "git"
ALLOWED_PATHS = ("exports/", "output/")


def run(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess:
    result = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    if check and result.returncode:
        print(f"[ERROR] {' '.join(cmd)}\n{result.stderr.strip()}")
        raise SystemExit(result.returncode)
    return result


def main() -> int:
    publish = "--push" in sys.argv
    branch_result = run([GIT, "branch", "--show-current"])
    current_branch = branch_result.stdout.strip()
    if not current_branch:
        print("[ABORT] Detached HEAD; checkout a feature branch first.")
        return 1
    if current_branch in {"main", "master"}:
        print(f"[ABORT] Refusing to publish from protected default branch '{current_branch}'.")
        return 1

    print(f"=== CIVID safe publisher ({current_branch}) ===")
    validation = run([sys.executable, "scripts/validate_dataset.py"], check=False)
    print(validation.stdout.strip())
    if validation.returncode:
        print("[ABORT] Validation failed. No build or publish was attempted.")
        return 1

    # Derived outputs only. Never renumber or rewrite source datasets.
    for script in (
        "scripts/generate_news_intelligence.py",
        "scripts/build_exports.py",
        "scripts/generate_html_dashboard.py",
    ):
        run([sys.executable, script])

    status = run([GIT, "status", "--short"]).stdout.strip()
    if not status:
        print("[OK] No working-tree changes.")
        return 0
    print("[INFO] Working-tree changes (review all before publishing):")
    print(status)

    if not publish:
        print("[DRY RUN] Nothing was staged or committed. Use --push only on a reviewed feature branch.")
        return 0

    # Never absorb files that the user had already staged for another purpose.
    staged_before = run([GIT, "diff", "--cached", "--name-only"]).stdout.splitlines()
    if staged_before:
        print("[ABORT] Git index already contains staged files. Commit or unstage them manually first.")
        print("\\n".join(staged_before))
        return 1

    # Explicit allowlist: source CSVs, staging, scripts, docs and unrelated files
    # cannot be swept into an automated commit.
    run([GIT, "add", "--", "exports/", "output/"])
    staged = run([GIT, "diff", "--cached", "--name-only"]).stdout.splitlines()
    if not staged:
        print("[OK] No generated export/output changes to commit.")
        return 0
    if any(not path.startswith(ALLOWED_PATHS) for path in staged):
        print("[ABORT] Staged path escaped the generated-output allowlist.")
        return 1

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    run([GIT, "commit", "-m", f"build: refresh derived CIVID outputs ({stamp})"])
    run([GIT, "push", "origin", current_branch])
    print(f"[OK] Pushed generated outputs to feature branch '{current_branch}'.")
    print("[NEXT] Open a pull request and obtain human review before merging.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
