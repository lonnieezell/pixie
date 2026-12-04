#!/usr/bin/env python3
"""Print the hint entries the orchestrator picks from: one per sub-feature in a
verifier's feature map.

  hints.py FEATURES_DIR

Each entry is the sub-feature line, then the entry points from its feature's
`How to get to it (user POV)` that apply to it. The map doesn't say which entry
point serves which sub-feature, so "applies" is a guess: they share a
meaningful word. A sub-feature that shares none gets every entry point of its
feature, which is how a user reaches the feature at all.

Never write this output into the walker's run folder. The walker asks for one
hint at a time; it never reads the list.
"""

import re
import sys
from pathlib import Path

GENERIC = set(
    (
        "the and that this with from into then them their your when what which only once each every "
        "document documents file files click type opens open shows show user page pane menu item "
        "button text name names"
    ).split()
)


def words(s):
    s = re.sub(r"`([^`]*)`", lambda m: re.sub(r"[-_]", " ", m.group(1)), s.lower())
    return {w for w in re.findall(r"[a-z]{4,}", s) if w not in GENERIC}


def section(text, heading):
    m = re.search(rf"^## {heading}[ \t]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def bullets(body):
    """Top-level bullets, each with its wrapped continuation lines."""
    return [b.strip() for b in re.split(r"\n(?=- )", body) if b.strip().startswith("- ")]


def render(features_dir):
    out = ["# Hint entries", ""]
    for f in sorted(Path(features_dir).glob("*.md")):
        if f.name == "README.md":
            continue
        text = f.read_text()
        m = re.search(r"^# (.+)$", text, re.M)
        title = m.group(1).strip() if m else f.stem
        entries = bullets(section(text, r"How to get to it \(user POV\)"))
        for sub in bullets(section(text, "Sub-features")):
            m = re.match(r"^- `([^`]+)`", sub)
            if not m:
                continue
            mine = words(sub)
            apply = [e for e in entries if words(e) & mine] or entries
            out += [f"## {title} › {m.group(1)}", "", sub[2:], "", "How to get to it:", *apply, ""]
    return "\n".join(out)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: hints.py FEATURES_DIR")
    print(render(sys.argv[1]))
