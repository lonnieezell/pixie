---
name: tdd
description: "Test-driven development, red then green in vertical slices, with failing-before and passing-after evidence. Use only when the user runs /tdd or explicitly asks for TDD or a failing test first, or when another skill (such as tackle) directs you here. Do not trigger on ordinary coding requests."
allowed-tools: Bash(git status:*), Bash(git diff:*), Bash(git log:*)
---

# TDD

Make the intended behavior executable before changing production code, one slice at a time, and finish with evidence a reviewer can replay: the test that went red for the right reason, then the same test green.

## Invocation

- **By the user (`/tdd …`):** the arguments are the task: a bug, a feature, or an issue reference. An optional `mode=bug` or `mode=feature` overrides mode detection. If the current branch is the repo's default branch, ask before the first commit whether to commit there or on a new branch.
- **By another skill:** the caller supplies the task and usually the mode. Follow the caller's rules for commits, branches, and asking questions. Never block on the human: where this skill says "confirm", state your assumption in the report and continue. Where it says "stop and report", return the **Report** (below) to the caller, and don't end the turn.
- **From an issue with a Reproduction test section** (filed by `checkup` or `catch`): that test failed on the code it was filed against. Use it as the seed of the first test. Run it first: it's a trustworthy red only if it still fails for the reason the issue gives.
- **From `diagnose`:** it also passes a minimised repro, its loop command and the confirmed root cause. The repro is the seed of the first test. The loop command is the fallback check for section 5, and the red to use if no test seam reproduces the bug. The root cause goes in the commit message body.

## 0. Orient

- Read `GLOSSARY.md` (if present) so test names and interface vocabulary match the domain, and respect ADRs in the area you are touching.
- Pick the mode:
  - **Bug mode:** existing behavior is wrong. One regression slice, occasionally two.
  - **Feature mode:** new or changed behavior. Several vertical slices.

## 1. Scope the relevant tests

Full suites are slow, so build a **relevant set** and use it for every run in this skill. The full suite belongs to CI or the caller.

- **What's in it:** the tests that exercise the production files you expect to touch, plus the tests of code that calls them directly. Don't chase transitive callers.
- **Write it down as runnable commands** and reuse exactly those. Each new test joins the set.
- **Time-box it.** If the baseline run takes more than about two minutes, narrow the set to the files closest to the seam and note what you dropped. If there are no relevant tests, say so and let the new ones be the set.

## 2. Baseline

Run the relevant set before writing anything.

- **Green:** record the command and the pass count, then continue.
- **Red:** do not fix unrelated failures. Record them as pre-existing (test names plus a one-line failure summary) and exclude them from the per-slice checks by name. If they touch the code you are about to change, stop and report, because a red baseline in your area makes every later signal ambiguous.
  - **Exception, bug mode:** if an existing failure shows the reported symptom, it *is* the bug. Use it as the first slice's red.
- **Couldn't run** (missing dependencies, no test database, a config error): that's not a baseline. Try the project's documented setup. If the set still won't run, stop and report.

## 3. Test list (plan, do not write)

Write down:

- **Seams:** the public interfaces you will observe behavior through, each with a one-line note on what testing there catches and what it misses.
- **Test list:** test *names only*, in build order. Names describe behavior ("rejects checkout when cart is empty"), not mechanism ("calls validator").
  - **Bug mode with an issue number:** the regression test's name starts with the issue, then the behavior, in the project's naming style: `testIssue142RejectsCheckoutWhenCartIsEmpty`, `issue_142_rejects_checkout_when_cart_is_empty`, or `"#142: rejects checkout when cart is empty"`.
  - **Extending an existing test:** say so on the list ("add case to `CartTotalTest::totals` data provider").
- **Home:** where the new code belongs. Before choosing, search for code that already does the job or owns that kind of work: a manager, service or action class, a hook, a shared helper. Search by what the code does, not only by the name you'd give it, and read how the nearest similar feature does it. Then write one line per piece of new logic: "extends `X`", or "new, because `Y`". Never go around a class that owns the job, such as calling an API directly when a manager wraps it.
- **Third copy:** if the change would add a third copy of the same rule or steps, extract it instead of copying it. "The rest of the codebase copies it too" is a reason to extract, not a reason to copy again. Code that only looks alike but would change for different reasons isn't a copy.
  - Do it before the first slice, on a green relevant set that includes tests for the existing copies. Move the existing copies over, re-run the set, and make it a separate refactor commit (unless the caller owns commits), so a reviewer can read it apart from the behavior change.
  - If it would reach well beyond the task (copies in unrelated areas, more than about five places to change, or copies with no tests), don't extract. List every copy's path under follow-ups in the report.

Confirm with the user when a seam introduces or changes a public interface, or the list has more than about five items. In bug mode, or when invoked by another skill, state the choice and continue.

The list is a plan, not a contract. Change it as each slice teaches you something. Write the tests one slice at a time, never in bulk up front: bulk tests check imagined behavior.

## 4. The loop, once per slice

1. **Predict the red.** Before running, write the failure you expect: the assertion message, the wrong value, or the missing symbol or route.
2. **Write one test case** at an agreed seam, to the standard in "A test worth keeping". If an existing test already covers this path with different inputs, add a case to its data provider or table, or turn it into one if it has several near-copies. Otherwise put the new test in the nearest existing test file.
3. **Run it** (just that test). Compare the output to the prediction.
   - **Matches:** the red is trustworthy. Save the output for the report.
   - **Passes:** the behavior already exists or the test does not reach it. Fix the test so it reaches the behavior. In feature mode, drop the slice if the behavior really exists. In bug mode, never drop the regression slice: if no seam you can test reproduces the bug, use the fallback in section 5 (from `diagnose`, its loop command), or stop and report "not reproduced at this seam".
   - **Fails differently** (compile error, setup error, wrong assertion): fix the *test* until it fails for the predicted reason. Do not touch production code yet. A missing function or class is an acceptable red only in feature mode, and only once: stub it so the next run fails on the assertion.
4. **Make it green with the least new code.** Call or extend the home from section 3 rather than writing a local version of it. Leave cases a later test will cover to that test.
5. **Run the test, then the relevant set.** Both green, or back to step 4. If a relevant test broke, you changed a contract. If the task asks for exactly that change in behavior, update the old test in this slice and list it in the report. Otherwise fix the code, or stop and report if the change seems needed but the task didn't ask for it.
6. **Tidy on green (optional).** Restructure only code touched in this slice, then rerun the relevant set. If this slice turned out to add a third copy, apply the third-copy rule from section 3 now, in its own commit after this slice's. Anything larger is a follow-up in the report.
7. **Commit** (unless the caller owns commits): the test and the fix together in one commit, made only once the tests pass. Never commit a failing test on its own.
   - **Stage by path.** `git add` only the files this slice changed. `git add -A`, `git add .` and `git commit -a` would sweep in someone's unrelated work.
   - **Message.** Use the caller's commit format, or else the repo's own convention (`git log`). Write the message to a temp file outside the repo with the Write tool, commit with `git commit -F FILE`, then delete the file. Never pass the message through a heredoc or `-F -`: in some sandboxed shells it silently creates no commit.
   - **Body.** Paste the red output from step 3, trimmed to the assertion and failure lines, so the history still shows it failed first. Replace any secret with `<REDACTED>`: commit history is permanent and often public. If a caller gave a root cause, state it too.

**Done (feature mode):** when every requirement in the task maps to a green test or a stated skip. Re-read the task to check, since the list will have changed along the way. Put any requirement without either in the report.

## A test worth keeping

- **It goes red if the behavior breaks.** Check each assertion for the misses reviewers find most: one that holds either way (a negated match, a value the test itself set), one that checks a key or row exists but not its value, one that checks only the last of several outputs, setup that never reaches the path the test is named for, and results that depend on the clock, the environment, ordering or config the test doesn't pin.
- **Its expected value has an independent source:** a literal, a worked example, the spec, or the bug report. Never compute it the way the code does.
- **It survives a refactor.** It acts and checks through the public interface (`createUser()` then `getUser()`, not a raw `SELECT`), and never asserts on private methods or internal call counts.
- **It mocks only at system boundaries:** third-party APIs, time, randomness. Prefer a real test database or temp directory to a mock, and never mock your own modules.

## 5. When a test is impractical

Prefer no new test over a bad one. If the only available test would fall short of the standard above, or would need broad harness setup, production-only state, slow end-to-end infrastructure, or large unrelated fixture churn, do not force it. Use the closest executable check instead, roughly in this order:

1. A targeted script or CLI command that reproduces the behavior.
2. A focused integration check against a real local dependency (test DB, local server).
3. Browser automation or a recorded manual reproduction for UI behavior.
4. A log or output assertion, or a snapshot comparison of real output.

For 2 and 3, use the project's verification skill (`.claude/skills/verify-*/`) if it has one, unless `docs/agents/pixie.json` sets `liveVerify.tdd` to `false`. It already knows how to launch, drive and clean up the app.

The fallback still follows red → green: capture it failing before the fix and passing after. State every skipped test in the report with the reason.

Keep throwaway repro scripts outside the repo (e.g. in a `mktemp -d` folder). Commit one only if it's worth keeping as a project script, and say so in the report.

## Guardrails

- Change an existing assertion, snapshot or fixture only when the expected behavior has genuinely changed, and say why in the report. Regenerating snapshots (`-u`) to get green edits the test to match the code.
- No broad fixture churn and no unrelated coverage expansion.
- When a bug reveals a whole class of failures, land the focused regression first, then list sibling cases as follow-ups.

## Report

Report evidence, not outcomes. Whether it goes to the user or to the calling skill, include:

- **Mode** and the **relevant set** commands, with anything dropped by the time-box.
- **Baseline:** pass count, plus any pre-existing failures that were excluded.
- **For each slice:** the test name (and whether it extended an existing test), the predicted failure, the actual red output (trimmed to the assertion), and the green run.
- **Home:** what the new code extends, or why it's new, and anything extracted under the third-copy rule.
- **Changed tests:** any existing test or snapshot updated because the behavior changed, and why.
- **Requirements without a test** (feature mode), from the done check.
- **Skipped tests:** what was skipped, why, and the fallback check with its before/after output.
- **Final relevant-set run** and whether the full suite was run (usually not).
- **Follow-ups:** sibling cases, tidy-ups deferred, repeated code left in place (with every copy's path), assumptions made instead of asking.
