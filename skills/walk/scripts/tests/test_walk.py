"""Tests for the walk skill's scripts: stage.py, hints.py and audit.py.

Run from the skill folder:  python3 -m unittest discover -s scripts/tests
"""

import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))

import audit  # noqa: E402
import hints  # noqa: E402
import stage  # noqa: E402

GOAL = textwrap.dedent(
    """\
    # Link two notes

    ## Goal

    Your note "Quarterly plan" mentions the budget. Make that mention a link to
    your Budget note, then follow the link.

    ## Stop

    Stop once the Budget note is open.

    ## Persona

    A project manager who uses only the keyboard.

    ## Setup

    1. In the scratch copy of "Quarterly plan", change `See [[Budget]] for the numbers.`
       to `See Budget for the numbers.`
    """
)

DEFAULT_PERSONAS = textwrap.dedent(
    """\
    # Goals

    ## Default persona

    A long-time Apple Notes user trying the app for the first time. Can see the screen and uses a mouse.

    ## Goals

    - [link-two-notes](link-two-notes.md)
    """
)

FEATURE = textwrap.dedent(
    """\
    # Note links

    Typing `[[` starts a link to another note.

    ## Sub-features

    - `suggest-title` after `[[`, typing shows matching titles.
    - `saved-copy` the saved copy on disk keeps it.

    ## How to get to it (user POV)

    - After `[[` in any note, start typing a title, then Tab.
    - Format menu: Insert Note Link… on a selection.

    ## Driving it with control-notes

    - secret driving detail

    ## Gotchas

    - none
    """
)


class StageTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.goal = self.tmp / "link-two-notes.md"
        self.goal.write_text(GOAL)
        self.brief = self.tmp / "brief-src.md"
        self.brief.write_text("# How to drive this app\n\nLook with `aria()`.\n")
        self.readme = self.tmp / "README.md"
        self.readme.write_text(DEFAULT_PERSONAS)
        self.out = self.tmp / "run" / "walk"

    def stage(self, *extra):
        return stage.main(
            ["--goal", str(self.goal), "--brief", str(self.brief), "--out", str(self.out),
             "--default-persona", str(self.readme), *extra]
        )

    def test_goal_md_drops_setup_and_persona(self):
        self.assertEqual(self.stage(), 0)
        goal_md = (self.out / "goal.md").read_text()
        self.assertIn("Make that mention a link", goal_md)
        self.assertIn("## Stop", goal_md)
        self.assertNotIn("## Setup", goal_md)
        self.assertNotIn("[[Budget]]", goal_md)
        self.assertNotIn("## Persona", goal_md)

    def test_persona_resolution_order(self):
        cases = [
            ([], "A project manager who uses only the keyboard."),
            (["--persona", "A poet on a trackpad."], "A poet on a trackpad."),
        ]
        for extra, expected in cases:
            with self.subTest(extra=extra):
                if self.out.exists():
                    for f in self.out.iterdir():
                        f.unlink()
                    self.out.rmdir()
                self.assertEqual(self.stage(*extra), 0)
                self.assertEqual((self.out / "persona.md").read_text().strip(), expected)

    def test_default_persona_used_when_goal_has_none(self):
        self.goal.write_text(GOAL.replace("## Persona\n\nA project manager who uses only the keyboard.\n\n", ""))
        self.assertEqual(self.stage(), 0)
        self.assertIn("A long-time Apple Notes user trying the app", (self.out / "persona.md").read_text())

    def test_no_persona_anywhere_fails(self):
        self.goal.write_text(GOAL.replace("## Persona\n\nA project manager who uses only the keyboard.\n\n", ""))
        self.readme.write_text("# Goals\n")
        self.assertEqual(self.stage(), 2)

    def test_prints_setup_steps(self):
        none_setup = GOAL.split("## Setup")[0] + "## Setup\n\nNone. The walk starts from the Baseline, with nothing open.\n"
        cases = [
            (GOAL, ["Setup to do before the walk", "See Budget for the numbers."]),
            (none_setup, ["No setup."]),
            ("Link the mention in Quarterly plan to the Budget note, then follow it.\n", ["No setup."]),
        ]
        for i, (goal, expected) in enumerate(cases):
            with self.subTest(goal=goal[:30]):
                self.goal.write_text(goal)
                out = subprocess.run(
                    [sys.executable, str(SCRIPTS / "stage.py"), "--goal", str(self.goal), "--brief",
                     str(self.brief), "--out", str(self.tmp / f"case-{i}" / "walk"),
                     "--default-persona", str(self.readme)],
                    capture_output=True, text=True,
                )
                self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
                for text in expected:
                    self.assertIn(text, out.stdout)

    def test_refuses_a_folder_that_already_has_files(self):
        self.out.mkdir(parents=True)
        (self.out / "journey.md").write_text("old")
        self.assertEqual(self.stage(), 2)

    def test_menus_snapshot_is_copied(self):
        menus = self.tmp / "menus.txt"
        menus.write_text("File\n  Export… [greyed out]\n")
        self.assertEqual(self.stage("--menus", str(menus)), 0)
        self.assertIn("[greyed out]", (self.out / "menus.txt").read_text())

    def test_check_passes_on_a_clean_folder(self):
        self.stage()
        self.assertEqual(stage.check(self.out, self.goal), [])

    def test_check_catches_leaks(self):
        cases = {
            "setup text": ("notes.md", "See [[Budget]] for the numbers."),
            "feature map": ("brief.md", "## How to get to it (user POV)\n- Type [[\n"),
            "unexpected file": ("hints.md", "nothing"),
        }
        for name, (fname, text) in cases.items():
            with self.subTest(name):
                self.stage()
                (self.out / fname).write_text(text)
                self.assertNotEqual(stage.check(self.out, self.goal), [])
                for f in self.out.iterdir():
                    f.unlink()
                self.out.rmdir()

    def test_check_allows_walker_output(self):
        self.stage()
        for name in ["journey.md", "findings.json", "metrics.json", "hint-1.md", "03-selected.png",
                     "03-selected.aria.txt", "12b-goto.png"]:
            (self.out / name).write_text("x")
        self.assertEqual(stage.check(self.out, self.goal), [])


class HintsTest(unittest.TestCase):
    def test_one_entry_per_sub_feature_with_matching_entry_points(self):
        tmp = Path(tempfile.mkdtemp())
        (tmp / "README.md").write_text("# index")
        (tmp / "note-links.md").write_text(FEATURE)
        text = hints.render(tmp)
        self.assertIn("## Note links › suggest-title", text)
        self.assertIn("## Note links › saved-copy", text)
        self.assertNotIn("secret driving detail", text)
        suggest = text.split("› suggest-title")[1].split("## ")[0]
        self.assertIn("After `[[`", suggest)
        self.assertNotIn("Insert Note Link", suggest)

    def test_sub_feature_with_no_overlap_gets_every_entry_point(self):
        tmp = Path(tempfile.mkdtemp())
        (tmp / "note-links.md").write_text(FEATURE)
        saved = hints.render(tmp).split("› saved-copy")[1]
        self.assertIn("After `[[`", saved)
        self.assertIn("Insert Note Link", saved)


def transcript(path, cwd, calls):
    with open(path, "w") as f:
        for i, (name, inp) in enumerate(calls):
            f.write(json.dumps({
                "cwd": str(cwd),
                "message": {"role": "assistant", "content": [
                    {"type": "tool_use", "id": f"t{i}", "name": name, "input": inp}]},
            }) + "\n")


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp())
        self.run = self.repo / "ai" / "walk" / "2026-12-04" / "link-two-notes" / "walk"
        self.run.mkdir(parents=True)
        self.harness = ".claude/skills/verify-app/scripts/bridge.mjs"
        self.tx = self.repo / "agent.jsonl"

    def audit(self, calls):
        transcript(self.tx, self.repo, calls)
        return audit.audit([self.tx], self.run, [self.harness])

    def test_reads_inside_the_run_folder_are_clean(self):
        rel = "ai/walk/2026-12-04/link-two-notes/walk"
        result = self.audit([
            ("Read", {"file_path": str(self.run / "goal.md")}),
            ("Read", {"file_path": str(self.run / "03-selected.png")}),
            ("Bash", {"command": f"B={self.harness}; EV={rel}\nnode $B js 'click(\"button\", \"Go\"); return aria()'"}),
            ("Bash", {"command": f"node {self.harness} screenshot {rel}/04-go.png && sleep 1"}),
            ("Write", {"file_path": str(self.run / "journey.md"), "content": "x"}),
            ("Bash", {"command": f"cat {rel}/hint-1.md"}),
            ("Bash", {"command": f"cd {self.run}; ls"}),
        ])
        self.assertEqual(result["outside"], [])
        self.assertEqual(result["dom"], [])
        self.assertEqual(result["images_viewed"], 1)
        self.assertEqual(result["total_tool_calls"], 7)
        self.assertEqual(result["harness_calls"], [
            "node $B js 'click(\"button\", \"Go\"); return aria()'",
            f"node {self.harness} screenshot {rel}/04-go.png",
        ])
        self.assertTrue(result["ok"])

    def test_flags_what_a_code_blind_walker_must_not_do(self):
        cases = {
            "read source": ("Read", {"file_path": str(self.repo / "src" / "App.tsx")}, "outside"),
            "read the verifier": ("Bash", {"command": f"cat {self.harness}"}, "outside"),
            "grep the repo": ("Grep", {"pattern": "Export", "path": str(self.repo / "src")}, "outside"),
            "list repo root": ("Bash", {"command": "ls"}, "outside"),
            "edit code": ("Edit", {"file_path": str(self.repo / "src" / "a.ts"), "old_string": "a", "new_string": "b"}, "outside"),
            "poke the DOM": ("Bash", {"command": f"node {self.harness} js 'return document.querySelector(\".x\").className'"}, "dom"),
            "call internals": ("Bash", {"command": f"node {self.harness} js 'return window.__TAURI__.core.invoke(\"x\")'"}, "dom"),
            "screenshot outside": ("Bash", {"command": f"node {self.harness} screenshot 04-go.png"}, "outside"),
        }
        for name, (tool, inp, bucket) in cases.items():
            with self.subTest(name):
                result = self.audit([(tool, inp)])
                self.assertEqual(len(result[bucket]), 1, result)
                self.assertFalse(result["ok"])

    def test_writes_the_result_to_out(self):
        transcript(self.tx, self.repo, [("Read", {"file_path": str(self.run / "goal.md")})])
        out = self.repo / "audit.json"
        self.assertEqual(audit.main(["--run", str(self.run), "--harness", self.harness,
                                     "--out", str(out), str(self.tx)]), 0)
        self.assertTrue(json.loads(out.read_text())["ok"])

    def test_since_flags_files_the_walk_left_in_the_repo(self):
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        (self.repo / ".gitignore").write_text("ai/\nagent.jsonl\nbefore.txt\n")
        (self.repo / "old-untracked.txt").write_text("there before")
        before = self.repo / "before.txt"
        self.assertEqual(audit.main(["--snapshot", str(before), "--repo", str(self.repo)]), 0)
        (self.repo / "--window").write_text("png bytes")  # the harness took a flag for a path
        (self.run / "05-ok.png").write_text("png bytes")   # inside RUN, and git-ignored
        transcript(self.tx, self.repo, [("Read", {"file_path": str(self.run / "goal.md")})])
        result = audit.audit([self.tx], self.run, [self.harness],
                             before.read_text().splitlines(), self.repo)
        self.assertEqual([o["detail"] for o in result["outside"]],
                         ["added or changed during the walk: --window"])
        self.assertFalse(result["ok"])

    def test_missing_transcript_exits_3(self):
        self.assertEqual(audit.main(["--run", str(self.run), "--agent-id", "nope-000"]), 3)

    def test_shell_plumbing_around_harness_calls_is_clean(self):
        cases = {
            "quoted separators": f"node {self.harness} js 'click(\"a\"); await sleep(50) || 1; return \"a|b\"'",
            "filter after a pipe": f"node {self.harness} js 'return aria()' | tail -8 | grep -v Decrease",
            "loop": f"B={self.harness}; for n in 2 3 4; do node $B js 'click(\"button\",\"Next page\")'; done",
            "if": f"if node {self.harness} js 'return 1'; then echo yes; fi",
            "redirect": f"node {self.harness} js 'return aria()' 2>&1 | head -40",
        }
        for name, command in cases.items():
            with self.subTest(name):
                result = self.audit([("Bash", {"command": command})])
                self.assertEqual(result["review"], [], result)
                self.assertEqual(result["outside"], [], result)


if __name__ == "__main__":
    unittest.main()
