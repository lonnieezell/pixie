#!/usr/bin/env python3
"""Seal a walker's run folder: put in it what the walker may read, and nothing else.

  stage.py --goal GOAL.md --brief BRIEF.md --out RUN/walk [--default-persona GOALS/README.md]
           [--persona "TEXT"] [--menus MENUS.txt]
  stage.py check --run RUN/walk --goal GOAL.md

Staging writes goal.md (the goal file without its Persona and Setup sections),
persona.md, brief.md and, when given, menus.txt. It prints the Setup steps for
the orchestrator, then checks the folder. Exit 0 = sealed, 1 = check failed,
2 = bad input.

The persona is the first of: --persona, the goal's `## Persona`, the
`## Default persona` section of --default-persona.

`check` lists anything in the folder a walker shouldn't see: an unexpected
file, a line of the goal's Setup, or feature-map text.
"""

import argparse
import re
import shutil
import sys
from pathlib import Path

ALLOWED = re.compile(
    r"^(goal\.md|persona\.md|brief\.md|menus\.txt|journey\.md|findings\.json|metrics\.json"
    r"|hint-\d+\.md|\d+[a-z]?-[\w.-]+)$"
)
FEATURE_MAP_MARKERS = ["## Sub-features", "How to get to it (user POV)", "## Driving it with", "## Gotchas"]


def section(text, heading):
    """Body of `## heading`, or None."""
    m = re.search(rf"^## {re.escape(heading)}[ \t]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else None


def without(text, *headings):
    for h in headings:
        text = re.sub(rf"^## {re.escape(h)}[ \t]*\n.*?(?=^## |\Z)", "", text, flags=re.M | re.S)
    return text.rstrip() + "\n"


def no_setup(body):
    """An empty Setup, or one that starts with "None" ("None. The walk starts from the Baseline.")."""
    return not body or re.match(r"none\b", body.strip(), re.I) is not None


def setup_lines(goal_text):
    """Distinctive lines of the Setup section: any of them in the run folder is a leak."""
    body = section(goal_text, "Setup") or ""
    if no_setup(body):
        return []
    lines = []
    for line in body.splitlines():
        line = re.sub(r"^\s*(\d+\.|-)\s*", "", line).strip()
        lines.append(line)
        lines.extend(re.findall(r"`([^`]{12,})`", line))
    return [l for l in lines if len(l) >= 20]


def check(run, goal_path):
    run, problems = Path(run), []
    secrets = setup_lines(Path(goal_path).read_text())
    for f in sorted(run.iterdir()):
        if f.is_dir() or not ALLOWED.match(f.name):
            problems.append(f"{f.name}: not a file the walker should have")
            continue
        if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".gif", ".webp"):
            continue
        text = f.read_text(errors="replace")
        for s in secrets:
            if s in text:
                problems.append(f"{f.name}: holds a line of the goal's Setup: {s[:60]}")
        for marker in FEATURE_MAP_MARKERS:
            if marker in text:
                problems.append(f"{f.name}: holds feature-map text ({marker})")
        if "## Setup" in text:
            problems.append(f"{f.name}: holds a Setup section")
    return problems


def main(argv):
    if argv and argv[0] == "check":
        p = argparse.ArgumentParser(prog="stage.py check")
        p.add_argument("--run", required=True)
        p.add_argument("--goal", required=True)
        a = p.parse_args(argv[1:])
        problems = check(a.run, a.goal)
        print("\n".join(problems) if problems else f"sealed: {a.run}")
        return 1 if problems else 0

    p = argparse.ArgumentParser(prog="stage.py")
    p.add_argument("--goal", required=True)
    p.add_argument("--brief", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--default-persona")
    p.add_argument("--persona")
    p.add_argument("--menus")
    a = p.parse_args(argv)

    out = Path(a.out)
    if out.exists() and any(out.iterdir()):
        print(f"{out} already has files. Stage each walk into a new folder.", file=sys.stderr)
        return 2
    goal = Path(a.goal).read_text()
    persona = a.persona or section(goal, "Persona")
    if not persona and a.default_persona and Path(a.default_persona).exists():
        persona = section(Path(a.default_persona).read_text(), "Default persona")
    if not persona:
        print("No persona: pass --persona, or add `## Default persona` to the goals README.", file=sys.stderr)
        return 2

    out.mkdir(parents=True, exist_ok=True)
    (out / "goal.md").write_text(without(goal, "Persona", "Setup"))
    (out / "persona.md").write_text(persona.strip() + "\n")
    shutil.copyfile(a.brief, out / "brief.md")
    if a.menus:
        shutil.copyfile(a.menus, out / "menus.txt")

    setup = section(goal, "Setup")
    print(f"staged {out}: " + ", ".join(sorted(f.name for f in out.iterdir())))
    print("\nNo setup." if no_setup(setup) else f"\nSetup to do before the walk:\n{setup}")

    problems = check(out, a.goal)
    if problems:
        print("\nNOT SEALED:\n" + "\n".join(problems))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
