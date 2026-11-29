#!/usr/bin/env python3
"""Preflight validation for a review branch.

This is not a Git hook and this script does not install one. Run it from
anywhere inside the repository before committing:

    python scripts/preflight.py

Exit code 0 means PASS; exit code 1 means FAIL with reasons.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ACTIVE_DOCS = (
    "AGENTS.md",
    "README.md",
    "AI_Engineering_Team.md",
    "plans/phase1-architecture-plan.md",
)
README_CONFIG_FIELDS = (
    "Project Configuration",
    "Primary entry document",
    "Configured language",
    "Preflight command",
)
AGENTS_BOOTSTRAP_HEADING = "## 2. Session 開始"
STALE_STATUS = re.compile(
    r"^\*\*Status:\*\*.*no implementation(?: has)? started",
    re.IGNORECASE | re.MULTILINE,
)
PASTE_INSTRUCTION = re.compile(
    r"the human will (?:paste|upload) the primary", re.IGNORECASE
)


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )


def git(*args: str) -> str:
    result = run(*args)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise RuntimeError(detail or f"git {' '.join(args)} failed")
    return result.stdout.strip()


def main() -> int:
    failures: list[str] = []
    notes: list[str] = []

    try:
        root = Path(git("rev-parse", "--show-toplevel"))
        branch = git("rev-parse", "--abbrev-ref", "HEAD")
        head = git("rev-parse", "--short", "HEAD")
    except RuntimeError as exc:
        print("FAIL")
        print(f"- cannot read repository: {exc}")
        return 1

    script_root = Path(__file__).resolve().parents[1]
    if os.path.normcase(str(script_root)) != os.path.normcase(str(root.resolve())):
        failures.append(
            "wrong repository: run scripts/preflight.py from its own repository "
            "or worktree"
        )

    try:
        git_dir = Path(git("rev-parse", "--git-dir"))
        if not git_dir.is_absolute():
            git_dir = (root / git_dir).resolve()
        for marker, label in (
            ("MERGE_HEAD", "merge"),
            ("rebase-merge", "rebase"),
            ("rebase-apply", "rebase"),
        ):
            if (git_dir / marker).exists():
                failures.append(f"{label} in progress")
    except RuntimeError as exc:
        failures.append(f"cannot inspect Git state: {exc}")

    base_result = run("rev-parse", "origin/main")
    base = base_result.stdout.strip() if base_result.returncode == 0 else None
    if base is None:
        failures.append("origin/main not found; fetch it before running preflight")

    for args, label in (
        (("diff", "--check"), "git diff --check"),
        (("diff", "--cached", "--check"), "git diff --cached --check"),
    ):
        result = run(*args)
        if result.returncode != 0:
            detail = (result.stdout or result.stderr).strip()
            failures.append(f"{label} failed" + (f": {detail}" if detail else ""))

    if branch == "main":
        failures.append("current branch is main; use a review branch")

    status_lines: list[str] = []
    try:
        status_lines = git("status", "--porcelain").splitlines()
    except RuntimeError as exc:
        failures.append(f"cannot read working tree status: {exc}")

    changed: list[str] = []
    if base:
        try:
            committed = set(git("diff", "--name-only", f"{base}...HEAD").splitlines())
            working = set(git("diff", "--name-only", base).splitlines())
            untracked = set(
                git("ls-files", "--others", "--exclude-standard").splitlines()
            )
            changed = sorted(item for item in committed | working | untracked if item)
        except RuntimeError as exc:
            failures.append(f"cannot compute change scope: {exc}")
        if not changed:
            notes.append("no changes relative to origin/main")

    for relative in ACTIVE_DOCS:
        path = root / relative
        if not path.is_file():
            failures.append(f"missing document: {relative}")
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            failures.append(f"{relative}: cannot read document: {exc}")
            continue
        if STALE_STATUS.search(text):
            failures.append(f"{relative}: stale Status header")
        if PASTE_INSTRUCTION.search(text):
            failures.append(f"{relative}: stale Human paste/upload instruction")

    readme = root / "README.md"
    if readme.is_file():
        try:
            readme_text = readme.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            failures.append(f"README.md: cannot read: {exc}")
            readme_text = ""
        for field in README_CONFIG_FIELDS:
            if readme_text and field not in readme_text:
                failures.append(f"README.md: missing Project Configuration field: {field}")

    agents = root / "AGENTS.md"
    if agents.is_file():
        try:
            agents_text = agents.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            failures.append(f"AGENTS.md: cannot read: {exc}")
            agents_text = ""
        if agents_text and AGENTS_BOOTSTRAP_HEADING not in agents_text:
            failures.append("AGENTS.md is missing the session bootstrap section")

    print("Preflight validation (not a Git hook)")
    print(f"repo: {root}")
    print(f"branch: {branch}  HEAD: {head}")
    print(f"base: origin/main {base or 'MISSING'}")
    print(f"working tree: {len(status_lines)} change(s)")
    print(
        f"changed files ({len(changed)}): "
        + (", ".join(changed) if changed else "none")
    )
    for note in notes:
        print(f"note: {note}")

    if failures:
        print("FAIL")
        for item in failures:
            print(f"- {item}")
        return 1

    print("PASS")
    print(
        "Docs-only changes do not require pytest. Code changes must report "
        "the actual test command, exit code and pass/fail count."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
