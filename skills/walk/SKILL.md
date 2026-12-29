---
name: walk
description: Walk one user goal (or every saved goal) through the real running app as a first-time user. A code-blind journey-walker agent drives the app through the project's verification skill, thinking aloud and asking for hints when stuck; a journey-triager agent that can read the code then sorts each finding as real, harness artifact or walker error. Writes a ranked report to ai/walk/, with harness gaps kept apart, then asks whether to fix, file or leave each finding.
disable-model-invocation: true
---

# Walk

Have a first-time user try to get one real thing done in the running app, and find where they lose their way: finding things, understanding them, knowing whether an action worked, recovering from a wrong turn. A **journey-walker** agent does the walking. It is code-blind: it sees only a sealed run folder and the screen, as the persona would. A **journey-triager** agent then checks every finding against the code and the app, because a walker that knows the app only through a test harness mixes real problems with harness artifacts and its own mistakes.

The territory is a **multi-screen task done by a persona**. `poke` reviews one section's code and expectations, `design-critique` judges one screen's visuals, and `break` attacks with hostile input. Leave those to them: a finding that is only a code bug, only a visual judgement or only an edge-case crash goes in the report's **Out of scope** list with a pointer to the right skill. An accessibility defect on the goal's path, confirmed by the triager, is a walk finding, not out of scope.

A journey that goes smoothly is a valid result: a walk with no real findings gets a report that says so. Never add, stretch, or upgrade a finding to fill a slot or a severity.

`SCRIPTS` is `${CLAUDE_SKILL_DIR}/scripts` (Python 3, standard library only). `REFS` is `${CLAUDE_SKILL_DIR}/references`.

## Inputs

- `/pixie:walk <goal file or goal text> [persona]`: one journey. A goal file is a path, or a name in the verifier's `goals/` folder. Goal text is the user's words ("send a beta reader a formatted copy of the book").
- `/pixie:walk all`: every goal file in `goals/`, one after another.

## 1. Find the verifier and check it

- Find the project's verification skill (`.claude/skills/verify-*/`, such as one made by `create-verifier`). Several: ask which. None: stop, and recommend `/pixie:create-verifier`. A walk has no fallback way to drive the app, because it needs the verifier's Baseline to reset between journeys and its feature map to answer hints.
- Check it against [verifier-needs.md](references/verifier-needs.md) from its SKILL.md, helper docs and feature files' Gotchas. Make the day folder `ai/walk/<YYYY-MM-DD>/` (`DAY`; add `-2`, `-3` if a report already exists there), and write the result to `DAY/verifier-check.md`: each need, present / partial / missing / n/a, with the line that shows it, and for each missing or partial need, the finding kinds it makes low-confidence (the reference's last column). Tell the user the missing items in one line, and carry on (N1 missing stops the run, as the reference says). The live probes come after launch, in step 3.
- Write the **driving brief** from the verifier's Drive section, following [brief-template.md](references/brief-template.md), to `ai/walk/brief-<app>.md`. Reuse it on later runs unless `git log` shows the verifier folder changed since the commit on its first line, or it has no such line. It says how to look and act, never where anything is.
- Check `git check-ignore -q ai/walk`. Only if that fails, add an `ai/` line to `.gitignore` (a project may ignore it another way, such as `.git/info/exclude`).

## 2. Agree on the goal and persona

Read [goal-files.md](references/goal-files.md) for the goal file format, personas and seeding. Goal files live in `.claude/skills/verify-<app>/goals/`, beside the feature map.

- **A goal file**: read it.
- **Goal text**: draft a goal file from it. If the text names a menu, button, panel or the feature's own label, reword it as the user's outcome and say why (naming the control is a hint). Add `## Stop` and `## Setup` if needed. Offer to save it to `goals/`.
- **`all`**: every file in `goals/` except its README.
- **No goals yet**, and none given: offer to seed three from the feature map, as the reference describes.

Resolve each journey's persona as the reference says. A goal file outside `goals/` works the same way; pass a persona you had to propose with `--persona`. Then show the user, for each journey: the goal as the walker will read it, the stop point, the persona, and a summary of the Setup. For `all`, also the order and a rough cost: each journey is one walker and one triager run, often 10–20 minutes. Ask once whether to go or change something. **Nothing launches before the user agrees.**

## 3. Launch

Follow the verifier's Launch and Doctor, and reach its Baseline. Track every process this run starts; step 11 stops them. Use one verifier instance for the whole run, and run journeys one at a time.

Then run the reference's **live probes**, add what they showed to `DAY/verifier-check.md`, and return to the Baseline. If a probe found a gap the brief doesn't mention, add it to the brief's "What this harness can't do", so the walker logs it as a limit.

## 4. Seal the run folder (each journey)

For a journey with goal slug `SLUG`: `JOURNEY` is `DAY/SLUG/`, and `RUN` is `JOURNEY/walk/`, the only folder the walker may read.

1. For a desktop app with a menu bar, save the verifier's live menu listing to `JOURNEY/menus.txt`.
2. Stage:
   ```bash
   python3 SCRIPTS/stage.py --goal GOAL_FILE --brief ai/walk/brief-<app>.md --out RUN \
     --default-persona .claude/skills/verify-<app>/goals/README.md [--persona "TEXT"] [--menus JOURNEY/menus.txt]
   ```
   It writes `goal.md` (without Persona and Setup), `persona.md`, `brief.md` and `menus.txt`, and prints the Setup steps.
3. Carry out the Setup through the verifier, in its scratch data, never in the fixture or the user's real data. Check the result the way the Setup says. Then run any one-time harness fix the verifier calls for (a script that makes a hidden window run animations, say) yourself, so the walker never runs page script.
4. Check the seal: `python3 SCRIPTS/stage.py check --run RUN --goal GOAL_FILE`. It fails on any unexpected file, any line of the Setup, or any feature-map text in `RUN`. Fix it before the walk. Never put hint entries, the feature map, the Setup or your own notes in `RUN`.
5. Snapshot the repo, so the audit can spot files the walk leaves outside `RUN`: `python3 SCRIPTS/audit.py --snapshot JOURNEY/repo-before.txt`.

## 5. Walk (each journey)

Start one `pixie:journey-walker` agent in the foreground. Give it the absolute path of `RUN` and nothing else: no summary of the app, no feature names, no tips. Keep its agent ID, and add up the tokens, tool uses and duration its results report.

**When it replies `HINT REQUEST: <…>`:**

1. Run `python3 SCRIPTS/hints.py .claude/skills/verify-<app>/features` and read the entries yourself. The output stays in this conversation: never write it to a file.
2. Pick the **one** entry for the sub-feature that does what the walker said it's trying to do. Don't add a second, and don't answer a question it didn't ask. If no entry fits, the answer is `no hint matches`, and the request is a **feature-map gap**.
3. Write `RUN/hint-N.md` (N counts from 1): the request on the first line, then the entry, or `no hint matches`.
4. Append to `JOURNEY/hints.md`: N, the request, the entry given (or the gap and which feature it belongs to).
5. Resume the same walker with SendMessage, if you have it: "Hint ready: read RUN/hint-N.md, then carry on." If you can't, start a new walker with the same prompt; it picks up from `journey.md`.

Repeat until it replies with its outcome. If it stops with neither an outcome nor a hint request, start it once more, the same way; if that fails too, the journey's outcome is `stuck`, and the report says why. If it never asked for a hint, write `JOURNEY/hints.md` as `No hints requested.`, so the triager knows.

## 6. Audit the walk (each journey)

```bash
python3 SCRIPTS/audit.py --run RUN --harness <each script or command the brief runs> --agent-id AGENT_ID \
  --since JOURNEY/repo-before.txt --out JOURNEY/audit.json
```

Pass `--agent-id` once for each walker you started. Then:

- `outside`: reads, searches or writes outside `RUN`, including files the walk left in the repo (a screenshot saved to the wrong place). Move a stray file into `JOURNEY` as evidence, and log the command that made it as a harness gap if the harness took a flag for a path. Look at each entry. One that could have shown the walker the code, the feature map, hints or the Setup is a **breach**: findings from the steps after it are low-confidence. A harmless one (listing the folder above `RUN`) is noted, not counted.
- `dom`: harness calls that read the page directly. Reading what the screen already shows is minor. Reading hidden state, classes or app internals is a breach, as above.
- `review`: shell commands the script couldn't classify. Read each one and decide.
- `images_viewed` over 15 breaks the budget: say so in the report. Use the audit's image count over the walker's own.
- Exit 3 means the transcript couldn't be found. Say in the report that code-blindness wasn't checked.

Now write `JOURNEY/setup.md`: what the Setup changed, and how it was checked. It goes outside `RUN`, and only now, because it can give the answer away.

## 7. Triage (each journey)

Start one `pixie:journey-triager` agent with the absolute paths of `RUN`, `JOURNEY` and the verifier's folder, plus what it needs to drive the running instance (its run folder, any shell quirk you hit), and nothing about what you think of the findings. It may drive the app to replay steps, and leaves `JOURNEY/triage.json`. Check that every walker finding has an entry. If not, or the file isn't valid JSON, ask it once to finish in the format its instructions give.

Then write `JOURNEY/metrics.json`:

```json
{"goal": "SLUG", "persona": "first sentence of persona.md", "outcome": "done | done-with-hints | stuck",
 "actions": 0, "backtracks": 0, "hints": 0, "images_viewed": 0, "dead_ends": [],
 "findings": 0, "splits": 0, "parts": {"real": 0, "harness artifact": 0, "walker error": 0},
 "tokens": 0, "tool_calls": 0, "minutes": 0, "code_blind": "clean | breach | not checked"}
```

The first six come from the walker's `metrics.json` (images from the audit), the counts from the triage, and the cost from the walker's agent results. `parts` counts verdicts by part, so a split's real half is counted as real; a finding that isn't split is one part. Leave the triager's own cost out; it goes in the report's footnote.

## 8. Next journey

Before the next journey, return to the verifier's Baseline the way it says (often Cleanup, Launch and Baseline again), and run its Doctor. A journey that starts from another journey's leftovers proves nothing.

## 9. Report

Write `DAY/report.md`. Rank **real** parts only, across all journeys: merge parts with the same root cause (list every journey and step they showed up in), then S1 to S4, and within a severity, the ones more journeys hit first. Number them `W1`, `W2`…

```markdown
# Walk: YYYY-MM-DD

- **Verifier:** verify-<app>, commit SHORT_SHA. Needs, after the live probes: 5 of 6 present; N4 partial (see Harness gaps).
- **Journeys:** 2, driven one at a time from the Baseline.

## Summary

Three to five lines: each journey's outcome, real findings by severity, and up to three to fix first (Findings below still lists every real one). If nothing is urgent, say "nothing urgent" instead of listing lesser items.

## Journeys

| Goal | Persona | Outcome | Actions | Backtracks | Hints | Images | Dead ends (steps) | Findings (splits) | Parts: real / artifact / walker error | Tokens | Tool calls | Time | Code-blind |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

## Findings

| # | Sev | Finding | Journey, steps | Q | Suggested action |
|---|---|---|---|---|---|
| W1 | S2 | "Add Link…" and "Add Note Link…" look alike; the walker took the wrong one | link-two-notes 3–7 | Q3 | fix |

### W1 [S2] Two link commands look alike, and the wrong one comes first
- **Journey:** link-two-notes, steps 3–7, Q3 (terminology). Walker said S2; triage kept S2.
- **What happened:** the user's side, from the walker's log, in plain words.
- **Why it's real:** the triager's reason, with `file:line` or the replay.
- **Evidence:** [05-add-link.png](link-two-notes/walk/05-add-link.png), journey.md step 04
- **Confidence:** high
- **Suggested action:** fix

## Hints and feature-map gaps

Each hint: the request, the entry given, whether it helped. Then each request no entry matched, as a gap in the feature map, with the feature it belongs to.

## Harness gaps

| # | Gap | Caused | Status | Goes to |
|---|---|---|---|---|
| H1 | Actions return before the selection toolbar appears; the walker read the screen too soon | link-two-notes J2 | probable | maintain-verifier |

Missing or partial verifier needs from step 1 come first. These never mix with the findings above.

## Dropped

Walker errors and harness artifacts, one line each with the triager's reason, so it's clear what was checked and why it was dropped.

## Code-blindness

Per journey: clean, or each breach and the findings it affects. Image budget overruns.

## Out of scope

Code bugs, visual judgements and crashes seen in passing, each with the skill that covers it (`poke`, `design-critique`, `break`).

## Not checked

Goal parts past a `## Stop`, steps the harness couldn't do, journeys that ended `stuck` and what they never reached.

## Earlier walks of the same goals

(Only if an earlier `ai/walk/*/` folder walked one of these goals.) Per goal: the earlier report, findings both runs found (with both W numbers), and ones only one run found. Where the two triages disagree on a verdict, say so: one of them is wrong.
```

Suggested actions: S1 and S2 → **fix**, S3 → **file**, S4 and by-design → **leave**. Low-confidence findings are **file** at most.

In the terminal, reply with the summary, the journeys table, each finding's title with its suggested action, the number of harness gaps, and the report's path. Keep it short; the detail is in the report.

## 10. Ask once: fix, file or leave

Ask once, with everything in one AskUserQuestion call:

1. **Findings** (only if any are real): apply the suggested actions (the default), or change some (the user names them, such as `W1 file, W4 fix`), or file them all, or leave them all.
   - **Fix**: test-first through the `tdd` skill, one test per finding for the state its steps reach (a role and name on a control, an empty state's message, a dialog's title). A change to a control's role or name can break the verifier's recipes: update the feature map in the same change. Afterwards, offer to walk that journey again.
   - **File**: one GitHub issue per finding, holding its entry from the report and the steps to reach it as user actions (menus, buttons, typed text). Describe the screenshots in words, since `ai/` is gitignored.
   - **Leave**: the report is saved, and nothing else changes.
2. **Label** (only if a suggested action is file): label the filed issues `ready-for-agent`, so `tackle` can take each to a PR? Recommend no: queuing them is the user's go-ahead, not yours. If `docs/agents/pixie-labels.md` exists, use its label for that role.
3. **Harness and map gaps** (only if there are any): run `/pixie:maintain-verifier` with this report as its input, file them as one issue for the verifier, or leave them.

## 11. Clean up

Whatever the user picked, and also when the run stops early: run the verifier's Cleanup, or stop each process this run started. Leave the user's own processes running. Keep `DAY`: the run folders, triage and audit are the evidence. New or changed goal files in the verifier's `goals/` stay; tell the user to commit them.
