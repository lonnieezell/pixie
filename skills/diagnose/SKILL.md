---
name: diagnose
description: "Diagnosis loop for bugs and performance regressions: build a failing feedback loop, minimise, test ranked hypotheses, confirm the root cause, then fix through the tdd skill. Use only when the user runs /diagnose or explicitly asks to diagnose or debug something, or when another skill (such as tackle) directs you here. Do not trigger on ordinary coding requests."
allowed-tools: Bash(git status:*), Bash(git diff:*), Bash(git log:*), Bash(git blame:*), Bash(git show:*), Bash(git grep:*)
---

# Diagnose

Find the first place the system went wrong, prove it with runtime evidence, and fix it there. Every shipped line traces to evidence. A change that "might help" is a hypothesis, not a fix, and it does not ship.

The whole method rests on one thing: a **tight feedback loop that goes red on this bug**. Without one, reading code produces theories, not diagnoses.

## Invocation

- **By the user (`/diagnose …`):** treat the arguments as the bug report or issue reference. Add `mode=diagnose-only` to stop at a cited diagnosis with no fix.
- **By another skill:** the caller supplies the report and usually the mode. Follow the caller's rules for commits and branches. Never wait on the human: where this skill says "show the user", put it in the report and keep going. Stop only with a verdict (see **Report**): **NOT REPRODUCED** at the Phase 1 gate, **INCONCLUSIVE** when no hypothesis survives, or **DIAGNOSED** when the fix needs a decision only a human can make. Return the report so the caller can label the issue and move on. A loop that needs a human (`hitl-loop.sh`) can't run here, so it counts as no loop: report **NOT REPRODUCED** and include the prepared script for a person to run.

Modes:

- **fix** (default): all phases, with the fix handed to the `tdd` skill.
- **diagnose-only**: Phases 0–5, then report. Use this for "why is this happening", live symptoms (leaks, spinning CPU), or when the user asked for no fix.

## Phase 0: Orient and redact

- Read `GLOSSARY.md` (if present) and the ADRs in the affected area.
- Write down the **user's exact symptom**: error text, wrong value, timing, and the surface it appeared on (HTTP route, CLI command, UI screen, queue job). Later phases verify against this, not against a nearby failure.
- **Redact every secret** in anything you show: commands, outputs, captured requests. Write `<REDACTED>` in its place, read credentials from environment variables in your scripts, and quote only the lines of an artifact that carry the signal. If redacted output is not enough to diagnose, say so.
- **Pick the environment.** Loops, probes, repeat runs, fuzzing and bisection run only against local or test environments. Read-only checks on a shared or staging system need the user's OK first. **Never write to production**, and never run a loop there. If the bug only shows in production, ask for a redacted artifact or for permission to add read-only instrumentation, as in the Phase 1 stop. Prefer a test database for loops that write data, or reset state between runs.
- **Make a scratch folder outside the repo** (`mktemp -d`). Every loop script, harness, replay file and captured artifact goes there. Nothing in it can be committed by accident, and it survives `git bisect` checkouts. Only code changes and tagged instrumentation go in the repo.

## Phase 1: Build the feedback loop

Most of the effort belongs here. Reproduce the bug **yourself, on the surface where the user saw it**, before asking anyone for anything. Work down this ladder and give every rung that fits this bug one serious try. Skip rungs that can't apply, with a one-line reason each.

1. A failing test at whatever seam reaches the bug.
2. An HTTP or CLI call against a local instance, asserting on its output.
3. A headless browser script that asserts on the DOM, console or network.
4. A captured request, payload or event log, replayed through the code path.
5. A throwaway harness: the smallest part of the system that reaches the bug path, with its boundaries faked.
6. A property or fuzz loop, for "sometimes wrong output".
7. A differential loop: the same input through two versions or configs, with the outputs diffed.
8. A person following a script, only when the user invoked this skill directly. Copy `scripts/hitl-loop.sh` from this skill's folder into the scratch folder and edit its steps. Then ask the user to run it with `! bash <path>`, because it reads from the keyboard and your Bash tool can't answer it. Their observations come back as `KEY=VALUE` lines.

**Verification skill.** If the project has one (`.claude/skills/verify-*/`) and `docs/agents/pixie.json` doesn't set `liveVerify.diagnose` to `false`, use it for rungs 2 and 3 instead of working out how to start the app. Launch and Doctor get an instance ready, `features/` says how a user reaches the feature that broke, and Drive has the real commands and selectors. Wrap the drive in a scratch-folder script that asserts the user's symptom.

**Gate: no loop, no hypotheses.** Phase 1 is done when you can name **one command** you have **already run** (show it and its redacted output) that is:

- [ ] **Red-capable:** it drives the real bug path and asserts the user's exact symptom, so it can go red on this bug and green once it is fixed. "Runs without erroring" does not count.
- [ ] **Deterministic:** the same verdict every run. For a flaky bug, raise the reproduction rate instead (repeat it, add load, narrow the timing window with tagged delays, shrink pools and timeouts), then pin the configuration that gives the high rate.
- [ ] **Fast:** seconds, not minutes.
- [ ] **Agent-runnable:** unattended, or rung 8.

For a **performance bug**, the symptom is a threshold. Prefer query count or allocations to wall time when they show the problem, since they vary less. Run the bad state several times and set the threshold clear of the spread. Green means under it on every one of several runs.

If you catch yourself reading code to build a theory before this command exists, stop. That is the exact failure this skill prevents.

**If you cannot build a loop** after working the ladder: stop and report **NOT REPRODUCED**. List each rung you tried and why it failed. Ask for exactly what would unblock it: access to the environment that reproduces it, a redacted artifact (HAR file, log dump, core dump, timestamped recording), or permission to add temporary instrumentation where it happens.

**If it "used to work"** and you can name a good state and a bad state, run `git bisect run <loop-command>` now, before forming theories. Bisect checks out old commits in the working tree, so:

- The tree must be clean (`git status --porcelain` prints nothing). If it isn't, stop and ask. Never stash or discard someone's work.
- The loop script exits `125` when a commit can't be tested (it doesn't build, or setup fails), so bisect skips it instead of blaming it.
- Old commits may run old migrations or setup code. Point the loop at a test database, never a shared one.
- Always finish with `git bisect reset`, even when bisect fails or you stop early. Check with `git status` that the repo is back on its branch.

## Phase 2: Reproduce and minimise

Confirm the loop shows the failure the **user** described, not a different one nearby, and keep its exact output for later comparison.

Then **minimise**: cut inputs, callers, config, data, and steps **one at a time**, rerunning the loop after each cut, until removing any remaining element turns the loop green. The minimised repro shrinks the hypothesis space and becomes the seed of the regression test.

## Phase 3: Hypothesise

List the plausible causes, ranked, **before testing any of them**: usually three to five, because a single hypothesis anchors on the first idea. If bisect or the minimised repro already points at one change, one or two are enough.

Look first at recent history: commits, linked issues, and dependency, config or schema changes around the lines the loop implicates. If the bug appears only after a restart or deploy, suspect persisted state: config files, caches (including compiled views, routes and opcache), lock files, serialized state, pending migrations.

Each hypothesis must be **falsifiable**: if **X** is the cause, then changing **Y** makes the bug disappear, and changing **Z** makes it worse. If you can't state the prediction, sharpen it or drop it.

Show the ranked list to the user (or put it in the report when invoked by a skill), since they may know something that re-ranks it. Don't wait for a reply.

## Phase 4: Probe

Choose each probe by **how much of the remaining hypothesis space it eliminates**, not by which hypothesis is ranked first.

- Each probe tests a specific prediction from Phase 3. Change **one variable at a time**.
- Prefer a debugger, REPL, profiler or query plan to logs. When you do log, log only at the boundaries that tell hypotheses apart. For live symptoms (leaks, hangs, spinning CPU), capture a heap snapshot, trace or CPU profile, and have a subagent reduce a large one to the lines that matter.
- **Tag every debug change** with one unique prefix for this session (for example `[DEBUG-a4f2]`), so cleanup is a single grep. That covers log lines, dumps, temporary assertions, and injected sleeps or delays (tag those in a comment).
- When evidence kills a hypothesis, **revert every change you made because of it** before moving on.
- When a result looks too easy or makes no sense, suspect the observation first: stale build, cached response, wrong environment, wrong process.

## Phase 5: Root-cause gate

Do not start a fix until all of these are true:

- [ ] **Mechanism confirmed** by runtime evidence: a probe whose result only the surviving hypothesis predicts. A plausible reading of the source does not count.
- [ ] **Legitimacy question answered:** is the state that triggered the symptom one the system may legitimately be in?
  - **Yes** (an empty cart, a network timeout, a missing optional field): the code that broke on it is the root cause. Handling the state there is the fix.
  - **No** (an order with a negative total, a session for a deleted user): a guard, retry, default or swallowed error where it broke would hide the bug. Trace back to what produced the state and fix that.
- [ ] **Pattern sweep done:** search for other places with the same fault (same call shape, same assumption, same copy-pasted block). List them. Fix them in this change when they are the same root cause, otherwise list them as follow-ups.
- [ ] **Instrumentation and refuted changes removed:** `git grep -n --untracked 'DEBUG-<prefix>'` returns nothing (without `--untracked`, grep misses new files), and `git status` shows no changes of yours left in the repo. Do this before the fix, because `tdd` commits as it goes and would commit any debug line left in a file it touches.

In **diagnose-only** mode, do Phase 7's cleanup, then write the report.

## Phase 6: Fix through tdd

Invoke the **`tdd`** skill in **bug mode**, passing:

- the minimised repro as the seed for the regression test,
- the root cause and the place the fix belongs,
- the pattern-sweep sites that are in scope,
- the Phase 1 loop command, which serves as tdd's fallback check when no good test seam exists.

**The correct-seam rule:** a regression test is only worth writing at a seam where it exercises the real bug pattern as it occurs at the call site. If the only seams available are too shallow (a single-caller unit test for a bug that needs a chain of callers), say so. **A missing seam is itself a finding:** the architecture is preventing this bug from being locked down. Record it in the report, and let tdd use the loop command as the before/after evidence instead.

Ship the smallest change the evidence justifies.

## Phase 7: Verify and clean up

- [ ] **Rerun the original, un-minimised Phase 1 loop** on the surface where the user saw the bug. It must be green. "Inconclusive" or a different surface is not a pass, so flag it. Unit tests show branch behavior, not that the bug is gone.
- [ ] tdd's regression test and relevant test set pass (or the missing seam is documented).
- [ ] No instrumentation: the Phase 5 grep still returns nothing.
- [ ] Anything started through the project's verification skill is torn down with that skill's Cleanup.
- [ ] The scratch folder deleted, or its path given to the user if they want to keep the harnesses.
- [ ] No bisect in progress.
- [ ] The root cause is stated in the commit or PR message.

## Report

Lead with a verdict:

- **FIXED:** root cause confirmed and fixed, original loop green.
- **DIAGNOSED:** root cause confirmed, no fix (diagnose-only mode, or the fix needs a decision the user must make).
- **NOT REPRODUCED:** no red-capable loop. Include the rungs tried and what is needed to unblock.
- **INCONCLUSIVE:** a loop exists but no hypothesis survived. Include what was eliminated and the next probes worth trying.

Then include, all redacted:

- **Symptom** as reported, and the **loop command** with its red output (and green output if fixed).
- **Minimised repro.**
- **Hypotheses:** each one, its prediction, and the evidence that killed or confirmed it.
- **Root cause:** the mechanism, file and symbol, and the answer to the legitimacy question.
- **Pattern sweep:** other sites found, which ones were fixed, which are follow-ups.
- **Fix and tdd evidence** (fix mode), or the missing-seam finding.
- **Always-on signal:** if the deciding fact took a deep dig to find, propose the cheap, permanent signal (a log line, an assertion, a metric, a better error message) that would have shown it at first glance.
