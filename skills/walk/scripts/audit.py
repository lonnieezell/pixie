#!/usr/bin/env python3
"""Audit a walker's transcript: did it stay code-blind, and what did it cost?

  audit.py --snapshot JOURNEY/repo-before.txt          (before the walk)
  audit.py --run RUN/walk --harness PATH [--harness PATH] [--since JOURNEY/repo-before.txt]
           [--out FILE] (--agent-id ID | TRANSCRIPT.jsonl ...)

--snapshot saves `git status` of the current repo. --since compares the repo
with it after the walk: any file the walk added or changed outside git-ignored
folders (a screenshot saved to the wrong place) counts as outside.

Prints JSON:
  tool_calls / total_tool_calls  every tool call, by tool
  images_viewed / images         images the walker opened with Read
  harness_calls  every harness command the walker ran, in order, as written
  outside   reads, searches and writes outside the run folder (a Read of source,
            `cat` of the verifier, `ls` of the repo root, an Edit of code, a
            screenshot saved outside the run folder, a stray file in the repo)
  dom       harness calls whose script reads the DOM or app internals directly
            (`document.`, `querySelector`, `__TAURI__`, a store) instead of the
            outline a user-level look gives
  review    shell commands the audit couldn't classify: read them yourself
  ok        true when outside and dom are both empty

--agent-id finds the transcript Claude Code keeps for a subagent, under
$CLAUDE_CONFIG_DIR or ~/.claude*/projects/*/*/subagents/agent-ID.jsonl. That
layout isn't a documented interface: when nothing is found, exit 3 and say so.
The script only reads.
"""

import argparse
import glob
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

IMAGE = re.compile(r"\.(png|jpe?g|gif|webp)$", re.I)
DOM = re.compile(
    r"document\.|querySelector|getElementBy|innerHTML|outerHTML|classList|className|\.dataset|getAttribute\("
    r"|__TAURI__|window\.__|localStorage|sessionStorage|getState\(|\binvoke\(|\bfetch\("
)
BENIGN = {"cd", "mkdir", "sleep", "echo", "printf", "true", "export", "wait", "set", "date"}
READERS = {
    "cat", "head", "tail", "less", "more", "ls", "find", "grep", "rg", "sed", "awk", "wc", "file", "stat",
    "tree", "open", "git", "jq", "strings", "xxd", "diff", "cp", "mv", "rm", "touch", "python", "python3", "node",
}
FILTERS = {"head", "tail", "grep", "rg", "sed", "awk", "wc", "jq", "sort", "uniq", "cut", "tr", "less", "more", "cat"}
LEAD_KEYWORDS = {"do", "then", "else", "elif", "if", "while", "until", "!", "time"}
SKIP_KEYWORDS = {"for", "done", "fi", "esac", "case", "{", "}"}
ASSIGN = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)=(.*)$", re.S)


def split_commands(cmd):
    """Split on ; & | and newlines outside quotes. Returns (piped, segment) pairs:
    piped is True when the segment reads the previous one's output."""
    parts, cur, quote, esc, piped = [], [], None, False, []
    prev = ""
    for i, ch in enumerate(cmd):
        if esc:
            cur.append(ch)
            esc = False
        elif ch == "\\" and quote != "'":
            cur.append(ch)
            esc = True
        elif quote:
            cur.append(ch)
            if ch == quote:
                quote = None
        elif ch in "'\"":
            cur.append(ch)
            quote = ch
        elif ch == "&" and (cmd[i - 1:i] == ">" or cmd[i + 1:i + 2] == ">"):
            cur.append(ch)  # 2>&1, &> file: a redirect, not a separator
        elif ch in ";&|\n":
            if "".join(cur).strip():
                parts.append("".join(cur))
                piped.append(prev == "|")
            cur = []
            # `a | b` pipes; `a || b` doesn't.
            prev = "|" if ch == "|" and cmd[i - 1:i] != "|" and cmd[i + 1:i + 2] != "|" else ch
            continue
        else:
            cur.append(ch)
    if "".join(cur).strip():
        parts.append("".join(cur))
        piped.append(prev == "|")
    return [(p, s.strip()) for p, s in zip(piped, parts)]


def tokens(segment):
    try:
        return shlex.split(segment)
    except ValueError:
        return segment.split()


def expand(token, env):
    return re.sub(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?", lambda m: env.get(m.group(1), m.group(0)), token)


def inside(path, run):
    p = os.path.realpath(path)
    return p == run or p.startswith(run + os.sep)


class Auditor:
    def __init__(self, run, harness):
        self.run = os.path.realpath(run)
        self.harness = [h for h in harness]
        self.result = {"tool_calls": {}, "total_tool_calls": 0, "images_viewed": 0, "images": [],
                       "harness_calls": [], "outside": [], "dom": [], "review": []}

    def is_harness(self, token, cwd):
        return any(token == h or token.endswith("/" + h.lstrip("./")) or
                   os.path.realpath(os.path.join(cwd, token)) == os.path.realpath(os.path.join(cwd, h))
                   for h in self.harness)

    def flag(self, bucket, tool, detail):
        self.result[bucket].append({"tool": tool, "detail": detail[:300]})

    def path_call(self, tool, path, cwd, write=False):
        path = path or cwd
        full = path if os.path.isabs(path) else os.path.join(cwd, path)
        if not inside(full, self.run):
            self.flag("outside", tool, ("write " if write else "") + path)
            return False
        return True

    def bash(self, command, cwd):
        env = {}
        for piped, seg in split_commands(command):
            toks = tokens(seg)
            if toks and toks[0] in SKIP_KEYWORDS:
                continue
            while toks and toks[0] in LEAD_KEYWORDS:
                toks = toks[1:]
            while toks and ASSIGN.match(toks[0]):
                k, v = ASSIGN.match(toks[0]).groups()
                env[k] = expand(v, env)
                toks = toks[1:]
            if not toks:
                continue
            toks = [expand(t, env) for t in toks]
            head = os.path.basename(toks[0])
            if head == "cd":
                target = toks[1] if len(toks) > 1 else os.path.expanduser("~")
                cwd = target if os.path.isabs(target) else os.path.join(cwd, target)
                continue
            if head in BENIGN:
                continue
            runs_harness = self.is_harness(toks[0], cwd) or (
                head in ("node", "python", "python3", "bash", "sh", "deno", "bun") and len(toks) > 1
                and self.is_harness(toks[1], cwd))
            if runs_harness:
                self.result["harness_calls"].append(seg)
                if DOM.search(seg):
                    self.flag("dom", "Bash", seg)
                for t in toks[1:]:
                    if IMAGE.search(t) and not inside(t if os.path.isabs(t) else os.path.join(cwd, t), self.run):
                        self.flag("outside", "Bash", "harness writes " + t)
                continue
            args = [t for t in toks[1:] if not t.startswith("-")]
            paths = [t for t in args if "/" in t or "." in t or os.path.exists(os.path.join(cwd, t))]
            # A filter fed by a pipe reads stdin; its pattern isn't a file.
            if head in FILTERS and piped and not any(os.path.exists(os.path.join(cwd, p)) for p in paths):
                continue
            if head in READERS:
                if not paths:
                    if not inside(cwd, self.run):  # `ls` with no path reads the current folder
                        self.flag("outside", "Bash", seg)
                    continue
                for p in paths:
                    full = p if os.path.isabs(p) else os.path.join(cwd, p)
                    if not inside(full, self.run) and not (head in ("grep", "rg", "sed", "awk") and p == args[0]):
                        self.flag("outside", "Bash", seg)
                        break
                continue
            self.flag("review", "Bash", seg)

    def call(self, name, inp, cwd):
        r = self.result
        r["tool_calls"][name] = r["tool_calls"].get(name, 0) + 1
        r["total_tool_calls"] += 1
        if name == "Read":
            path = inp.get("file_path", "")
            if self.path_call(name, path, cwd) and IMAGE.search(path):
                r["images_viewed"] += 1
                r["images"].append(os.path.basename(path))
            elif IMAGE.search(path):
                r["images_viewed"] += 1
        elif name in ("Grep", "Glob"):
            self.path_call(name, inp.get("path"), cwd)
        elif name in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
            self.path_call(name, inp.get("file_path") or inp.get("notebook_path", ""), cwd, write=True)
        elif name == "Bash":
            self.bash(inp.get("command", ""), cwd)


def repo_status(repo):
    """`git status` lines of the repo (ignored files left out), or None outside git."""
    out = subprocess.run(["git", "-C", str(repo), "status", "--porcelain", "--untracked-files=all"],
                         capture_output=True, text=True)
    return sorted(out.stdout.splitlines()) if out.returncode == 0 else None


def audit(transcripts, run, harness, before=None, repo="."):
    a, seen = Auditor(run, harness), set()
    for t in transcripts:
        for line in open(t, encoding="utf-8"):
            try:
                o = json.loads(line)
            except json.JSONDecodeError:
                continue
            msg = o.get("message")
            if not isinstance(msg, dict) or not isinstance(msg.get("content"), list):
                continue
            for block in msg["content"]:
                if isinstance(block, dict) and block.get("type") == "tool_use" and block.get("id") not in seen:
                    seen.add(block.get("id"))
                    a.call(block.get("name", ""), block.get("input") or {}, o.get("cwd") or os.getcwd())
    r = a.result
    if before is not None:
        for line in sorted(set(repo_status(repo) or []) - set(before)):
            a.flag("outside", "repo", "added or changed during the walk: " + line[3:])
    r["transcripts"] = [str(t) for t in transcripts]
    r["ok"] = not r["outside"] and not r["dom"]
    return r


def find_transcripts(agent_id):
    roots = [os.environ.get("CLAUDE_CONFIG_DIR")] + glob.glob(os.path.expanduser("~/.claude*"))
    found = set()
    for root in filter(None, roots):
        found.update(glob.glob(os.path.join(root, "projects", "*", "*", "subagents", f"agent-{agent_id}.jsonl")))
    return sorted(found)


def main(argv):
    p = argparse.ArgumentParser(prog="audit.py")
    p.add_argument("--snapshot", help="save the repo's git status to this file, and stop")
    p.add_argument("--since", help="a --snapshot file: flag repo files the walk added or changed")
    p.add_argument("--repo", default=".")
    p.add_argument("--run")
    p.add_argument("--harness", action="append", default=[])
    p.add_argument("--agent-id", action="append", default=[])
    p.add_argument("--out", help="also write the JSON to this file")
    p.add_argument("transcripts", nargs="*")
    a = p.parse_args(argv)
    if a.snapshot:
        status = repo_status(a.repo)
        if status is None:
            print(f"{a.repo} is not a git repo: no snapshot", file=sys.stderr)
            return 2
        Path(a.snapshot).write_text("".join(line + "\n" for line in status))
        return 0
    if not a.run:
        p.error("--run is required")
    before = Path(a.since).read_text().splitlines() if a.since else None
    transcripts = list(a.transcripts)
    for agent_id in a.agent_id:
        transcripts += find_transcripts(agent_id)
    result = (audit(transcripts, a.run, a.harness, before, a.repo) if transcripts
              else {"ok": None, "error": "no transcript found; the audit couldn't run"})
    text = json.dumps(result, indent=2)
    if a.out:
        Path(a.out).write_text(text + "\n")
    print(text)
    return 0 if transcripts else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
