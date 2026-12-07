#!/usr/bin/env python3
"""Create one GitHub issue per open task in TODO.md.

Each task line must look like:
    - [ ] **[A]** `be` Task text

The area tag becomes a label, the repo tag picks the repository, and the
stage heading becomes a label plus a milestone. Already-ticked tasks
(`- [x]`) and tasks whose title already exists as an issue are skipped,
so the script is safe to run again after adding new tasks.

Requires the GitHub CLI (`gh`), logged in with write access to the repos.

Usage:
    python3 scripts/create_issues.py                 # dry run: print what would be created
    python3 scripts/create_issues.py --apply         # create labels, milestones and issues
    python3 scripts/create_issues.py --repos fe,be   # only some repositories
    python3 scripts/create_issues.py --apply --project "CodeRoom"   # also add to a Project board
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

ORG = "sudo3141"

REPOS = {
    "fe": f"{ORG}/ssd-frontend",
    "be": f"{ORG}/ssd-backend",
    "db": f"{ORG}/ssd-database",
    "org": f"{ORG}/.github",
}

AREA_LABELS = {
    "A": ("area:A", "1f77b4", "Rooms & real-time editing"),
    "B": ("area:B", "2ca02c", "Sharing & communication"),
    "C": ("area:C", "d62728", "Accounts, admin & email"),
    "All": ("area:shared", "7f7f7f", "Shared / infrastructure"),
}

STAGE_COLORS = ["c5def5", "bfd4f2", "a2c4f0", "7fa8e0", "5a8ad0"]

# Stages up to and including this number belong to the "Checkpoint 2" milestone.
CHECKPOINT_2_LAST_STAGE = 2
MILESTONES = {
    "Checkpoint 2": "At least 4 working use cases (weeks 11/12)",
    "Final presentation": "Full application, slides and live demo (weeks 13/14)",
}

TODO_URL = f"https://github.com/{ORG}/.github/blob/main/TODO.md"
SPEC_URL = f"https://github.com/{ORG}/.github/blob/main/SSD%20Project%20Specification.md"

TASK_RE = re.compile(r"^- \[(?P<done>[ xX])\] \*\*\[(?P<area>A|B|C|All)\]\*\* `(?P<repo>fe|be|db|org)` (?P<text>.+)$")
STAGE_RE = re.compile(r"^## Stage (?P<num>\d+) – (?P<name>.+)$")
SECTION_RE = re.compile(r"^### (?P<name>.+)$")


@dataclass
class Task:
    title: str
    area: str
    repo_key: str
    stage_num: int
    stage_name: str
    section: str | None

    @property
    def repo(self) -> str:
        return REPOS[self.repo_key]

    @property
    def stage_label(self) -> str:
        return f"stage:{self.stage_num}"

    @property
    def milestone(self) -> str:
        return "Checkpoint 2" if self.stage_num <= CHECKPOINT_2_LAST_STAGE else "Final presentation"

    @property
    def labels(self) -> list[str]:
        return [AREA_LABELS[self.area][0], self.stage_label]

    def body(self) -> str:
        area_name = AREA_LABELS[self.area][2]
        lines = [
            f"**Stage:** Stage {self.stage_num} – {self.stage_name}",
        ]
        if self.section:
            lines.append(f"**Section:** {self.section}")
        lines += [
            f"**Area:** {self.area} – {area_name}",
            f"**Milestone:** {self.milestone}",
            "",
            f"Generated from [TODO.md]({TODO_URL}). Use cases (UCx) are described in the "
            f"[project specification]({SPEC_URL}).",
        ]
        return "\n".join(lines)


def clean_title(text: str) -> str:
    # Drop markdown emphasis (*Stretch:*, **bold**) but keep `code` spans.
    return re.sub(r"\*+([^*]+)\*+", r"\1", text).strip()


def parse_todo(path: Path) -> tuple[list[Task], dict[int, str], list[str]]:
    tasks: list[Task] = []
    stages: dict[int, str] = {}
    problems: list[str] = []
    stage_num, stage_name, section = None, None, None

    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.rstrip()
        if m := STAGE_RE.match(line):
            stage_num, stage_name, section = int(m["num"]), m["name"].strip(), None
            stages[stage_num] = stage_name
            continue
        if m := SECTION_RE.match(line):
            section = m["name"].strip()
            continue
        if not line.startswith("- ["):
            continue
        m = TASK_RE.match(line)
        if not m:
            problems.append(f"line {lineno}: task line not in the expected format: {line}")
            continue
        if m["done"].lower() == "x":
            continue
        if stage_num is None:
            problems.append(f"line {lineno}: task appears before any '## Stage N – ...' heading")
            continue
        tasks.append(Task(clean_title(m["text"]), m["area"], m["repo"], stage_num, stage_name, section))
    return tasks, stages, problems


def gh(*args: str, check: bool = True) -> str:
    result = subprocess.run(["gh", *args], capture_output=True, text=True)
    if check and result.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)}\n{result.stderr.strip()}")
    return result.stdout


def ensure_labels(repo: str, stages: dict[int, str]) -> None:
    for name, color, desc in AREA_LABELS.values():
        gh("label", "create", name, "--color", color, "--description", desc, "--force", "-R", repo)
    for num, name in stages.items():
        color = STAGE_COLORS[min(num, len(STAGE_COLORS) - 1)]
        gh("label", "create", f"stage:{num}", "--color", color, "--description", name[:100], "--force", "-R", repo)


def ensure_milestones(repo: str) -> None:
    existing = {m["title"] for m in json.loads(gh("api", f"repos/{repo}/milestones?state=all&per_page=100"))}
    for title, desc in MILESTONES.items():
        if title not in existing:
            gh("api", f"repos/{repo}/milestones", "-f", f"title={title}", "-f", f"description={desc}")


def existing_titles(repo: str) -> set[str]:
    out = gh("issue", "list", "-R", repo, "--state", "all", "--limit", "1000", "--json", "title")
    return {i["title"] for i in json.loads(out)}


def main() -> int:
    parser = argparse.ArgumentParser(description="Create GitHub issues from TODO.md")
    parser.add_argument("--todo", type=Path, default=Path(__file__).resolve().parent.parent / "TODO.md")
    parser.add_argument("--apply", action="store_true", help="actually create issues (default: dry run)")
    parser.add_argument("--repos", default="fe,be,db,org", help="comma-separated repo keys: fe,be,db,org")
    parser.add_argument("--project", help="title of an org Project board to add every issue to")
    parser.add_argument("--delay", type=float, default=1.5, help="seconds between issue creations")
    args = parser.parse_args()

    wanted = {k.strip() for k in args.repos.split(",") if k.strip()}
    unknown = wanted - REPOS.keys()
    if unknown:
        print(f"Unknown repo keys: {', '.join(sorted(unknown))}", file=sys.stderr)
        return 2

    tasks, stages, problems = parse_todo(args.todo)
    for p in problems:
        print(f"WARNING {p}", file=sys.stderr)
    tasks = [t for t in tasks if t.repo_key in wanted]

    by_repo: dict[str, list[Task]] = {}
    for t in tasks:
        by_repo.setdefault(t.repo, []).append(t)

    if not args.apply:
        for repo, repo_tasks in by_repo.items():
            print(f"\n=== {repo} ({len(repo_tasks)} issues) ===")
            for t in repo_tasks:
                print(f"  [{t.milestone:<18}] [{', '.join(t.labels):<20}] {t.title}")
        print(f"\nDry run: {len(tasks)} issues across {len(by_repo)} repos. Re-run with --apply to create them.")
        return 0

    try:
        gh("auth", "status")
    except (RuntimeError, FileNotFoundError) as e:
        print(f"GitHub CLI is not installed or not logged in:\n{e}", file=sys.stderr)
        return 1

    created = skipped = failed = 0
    for repo, repo_tasks in by_repo.items():
        print(f"\n=== {repo} ===")
        ensure_labels(repo, stages)
        ensure_milestones(repo)
        seen = existing_titles(repo)
        for t in repo_tasks:
            if t.title in seen:
                print(f"  skip (exists)  {t.title}")
                skipped += 1
                continue
            cmd = ["issue", "create", "-R", repo, "--title", t.title, "--body", t.body(),
                   "--milestone", t.milestone]
            for label in t.labels:
                cmd += ["--label", label]
            if args.project:
                cmd += ["--project", args.project]
            try:
                url = gh(*cmd).strip()
                print(f"  created        {url}  {t.title}")
                seen.add(t.title)
                created += 1
            except RuntimeError as e:
                print(f"  FAILED         {t.title}\n{e}", file=sys.stderr)
                failed += 1
            time.sleep(args.delay)

    print(f"\nDone: {created} created, {skipped} skipped, {failed} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
