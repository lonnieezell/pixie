---
name: break
description: Beta-test the running app like a thorough, mischievous user, trying hostile inputs, interrupted flows and odd sequences until something breaks. Black-box only, whole app by default or one feature when named. Drives the app through the project's verification skill when one exists. Writes a ranked report of reproducible bugs to ai/break/.
disable-model-invocation: true
---

# Break

Act as a very thorough beta tester. Drive the running app the way a user does and try to make it fail: odd inputs, interrupted flows, actions in the wrong order, two things at once. Every bug you report comes with steps someone else can replay.

An app that holds up is a valid result, and the report says so. Never add, stretch, or upgrade a bug to fill a slot or a severity. The **Held up** list is what makes a clean run mean something.

This is **black-box** testing. Don't read the app's source to hunt for bugs. A beta tester can't, and a bug found from the outside is one a user will hit. Reading code steers you toward what the author thought about, and the interesting bugs live in what they didn't. You may read what a user or tester would have: the verification skill and its feature map, the README and user docs, and the app itself. If you need to know why something broke, that's a job for `diagnose`, not this skill.

`poke` is the sibling skill: it reviews one section from the code and the UI together. `break` stays outside the app and goes wide.

## Inputs

- **Scope** (optional). With no argument, test the whole app. With one, such as `/pixie:break checkout` or `/pixie:break file uploads`, test only that feature or aspect. Match it to the feature map's entries when there's a map. An aspect can cut across features ("file uploads", "anything with dates"); then include every feature that has it. If the scope could mean more than one thing, list the candidates and ask once.
- **Focus** (optional). The user may name a kind of attack ("just input validation", "concurrency"). Then draw mainly from that part of the catalogue.

## Step 1: Get the app running

Pick the first option that works and say which one you're using:

1. **Project verification skill**: a local skill such as `.claude/skills/verify-<app>/`, made by `create-verifier`. Skip it if `docs/agents/pixie.json` sets `liveVerify.break` to `false`. Follow its Launch, Doctor and Cleanup steps exactly, and read its `features/` map. The map is your list of features, entry points and stable handles.
2. **App automation MCP**: tools connected to the real app that can screenshot, read the DOM, click, type and read logs (for Tauri, a bridge such as `@hypothesi/tauri-mcp-server`).
3. **Browser automation** against the dev server: Playwright or a connected browser tool. For a CLI, a PTY or tmux session. For an API, plain HTTP.
4. **Computer use** against the built app. Slow, so keep it to the highest-risk flows.

If you used anything other than option 1, suggest `/pixie:create-verifier` in one line of the report's summary. A verification skill makes the next run faster and more thorough. If nothing can drive the app, stop and say what would enable it. There's no code-only mode, because a beta tester who can't use the app has nothing to report.

**Test data only.** Run against a local or disposable instance with its own data directory or test database, never production and never the user's real data. If the verifier doesn't give you one and you can't tell, ask before you mutate anything. When you start an instance yourself, give it a freshly made, uniquely named data folder (for example from `mktemp -d`), never a fixed or shared path. If another process writes to it, its changes will look like app bugs. The payloads in the catalogue are probes against your own local instance. Keep repeated actions to a handful, not a load test.

Track every process you start. Step 5 stops them.

## Step 2: Learn the app as a user

Before attacking, use the app normally. Walk the happy path of each feature in scope once, from the entry points the feature map lists (or the ones you discover in the UI). This does two things: it proves the baseline works, so later failures are real, and it shows you the app's states, inputs and where data is saved.

If a happy path fails, that's already an S1 or S2 finding. Record it and move on to the next feature, since attacks on top of a broken baseline produce noise.

Then write a short **test charter** per feature, as a working note (it goes into the report):

- **Inputs**: every field, upload, argument, parameter or gesture a user controls, with its apparent type (text, number, date, file, choice). The same value often has several ways in: create, edit, rename, import. List each one separately. An edit form often checks less than the create form, so an attack that a create form handles safely still needs trying on every other way in.
- **State**: what gets created, changed or deleted, and where you can see it again (a list, a detail page, a CLI read command, a reload).
- **Flows**: multi-step paths, and the points where a user can leave mid-way.
- **Neighbours**: other features that show or depend on this one's data.
- **Attacks**: the ones from [references/attacks.md](references/attacks.md) that fit these inputs, states and flows. Pick the attacks that fit the feature instead of running the whole catalogue. A search box needs the text attacks, while a wizard needs the navigation ones.

For a whole-app run with more than about 8 features, rank them by risk first: features that save or delete data, handle money or permissions, or take free-form input go first and get the most attacks. Show the user the ranked list and how deep you plan to go on each, then start.

## Step 3: Attack

Work feature by feature. For each attack:

1. Start from a known state (the verifier's baseline, or a fresh record you created). Attack records that have something to lose: a project with tasks, an account with orders, a folder with files. An empty record can't show data loss, so a rename or delete on one tells you very little.
2. Do the attack through the real user path.
3. Check everything a user could notice, not just the screen in front of you:
   - what the UI, output or response shows
   - console errors, app logs, failed network or IPC calls, non-zero exit codes
   - the saved result, seen a second way: reload, reopen, restart, or read it from another entry point. A value that looks right but saved wrong is the bug that hurts most.
4. Write one line in the attack log: feature, attack, what happened, held or broke.

**When something breaks:**

- Reproduce it from a clean state. Then cut the steps down to the fewest that still trigger it.
- If it doesn't reproduce every time, try it at least three times and report the rate ("4 of 5 tries").
- Capture evidence. Prefer text: the DOM or accessibility snapshot, the log line, the response body, the terminal transcript. Save screenshots by path into the run's folder (see **Report**) and view one only when the problem is visual.
- **Probe its neighbours.** A bug is a clue. If a long name breaks the project title, try it in every other name field. If double-submit creates two orders, try it on every other create button. Bugs cluster, and siblings are often cheaper to find than new bugs.

**Stay on the user's side of the glass.** Use the app's own UI, commands and public API. Editing the database, calling internal endpoints or setting state directly can create failures no user could reach. The exception is checking a side effect read-only, the way the verifier's proof rules allow.

**Notice what you didn't attack for.** Beta testers also report confusing labels, dead ends, missing confirmation before something destructive, and lost work. Record these when they get in your way, and keep the focus on breakage.

### Parallel runs (optional)

If the verification skill says two instances can run side by side (separate ports and data directories), and the scope has several features, you may hand features to background `general-purpose` subagents, one feature each, each with its own instance. Give each one the verifier's path, its feature's charter, the attack catalogue, the black-box rule, and the finding format below. Tell each to report only bugs it reproduced, and that a feature with no bugs is a fine answer. Have each return its findings and attack log rather than writing the report. If the verifier doesn't promise isolation, drive one instance yourself; two testers in one instance corrupt each other's results.

## Step 4: Rank

Deduplicate: siblings with one root symptom become one finding that lists every place it shows up.

Mark each finding **confirmed** (reproduced from a clean state) or **intermittent** (with its rate). Drop anything you saw once and could not get again, but list it under "Seen once" so it isn't lost.

Rank by severity, the same scale `poke` uses:

- **S1**: data loss or corruption, crash, security exposure, or a blocked core task
- **S2**: wrong result or broken behaviour in a common flow
- **S3**: wrong behaviour in an uncommon flow, missing guard, confusing dead end
- **S4**: polish

Within a severity, list findings from the most-used flows first.

## Step 5: Clean up

Stop every process this run started, using the verifier's Cleanup when there is one. Leave the user's own processes running. Remove test data you created where the verifier says to, and keep all evidence.

## Report

Write the report to `ai/break/<YYYY-MM-DD>-<scope-slug>.md` in the project root (`whole-app` when there was no scope). Save screenshots and other evidence in `ai/break/<YYYY-MM-DD>-<scope-slug>/` and link them by relative path. If `.gitignore` doesn't already ignore `ai/`, add an `ai/` line to it.

Start with a verdict: **held up**, **held up with small bugs**, or **broke**, and one sentence on why. Then a summary of 3 to 5 lines: the scope, how the app was driven, how many attacks were tried, counts by severity, and up to three bugs to fix first (the entries below still list every bug). If nothing is urgent, say "nothing urgent" instead of listing lesser bugs.

Then one entry per finding, grouped by severity. Every finding gets the full entry, S4 included: whoever fixes it needs the steps, and a one-line note gets skipped or misread.

```
### [S1][confirmed] Saving a project with a 300-character name wipes its tasks
Feature: projects (features/projects.md)
Steps:
  1. Open any project with tasks.
  2. Choose "Rename" and paste a 300-character name.
  3. Press Enter, then reload the page.
Expected: the name is rejected with a message, or saved in full; the tasks are untouched.
Actual: the name is saved cut to 255 characters and the task list is empty after reload. The API returned 500 on the task fetch.
Rate: 5 of 5
Also in: workspace rename, label rename (same truncation, no data loss)
Evidence: ai/break/2026-12-03-whole-app/project-rename.aria.txt, server log line "value too long for type character varying(255)"
```

Steps use what a user sees and types: button labels, menu paths, commands. No selectors or function names, so anyone can replay them. Leave out suggested fixes. You haven't read the code, and a guess would only mislead whoever picks it up.

End with:

- **Held up**: per feature, the attacks that were tried and passed, as a compact list. This is what makes "no bugs found" mean something.
- **Seen once**: things that went wrong once and could not be reproduced.
- **Not tested**: features or attacks in scope that you couldn't reach, and why. Black-box testing can't reach some bugs, such as a damaged data file or two slow requests racing. Say so, and point to `/pixie:poke` or `/pixie:checkup` for a review that reads the code.
- **Map gaps**: features or entry points you found in the app that the verifier's feature map doesn't list. Suggest `/pixie:maintain-verifier` if there are any.

In the terminal, reply with the summary and the report's path.

## Follow-up

Offer to file the S1 and S2 findings, or any the user picks, as GitHub issues, one per finding, so `tackle` can take each one to a PR. Each issue body holds the finding entry. Describe screenshot evidence in words, since `ai/` is gitignored and the images won't reach GitHub. Ask whether to label them `ready-for-agent`. If `docs/agents/pixie-labels.md` exists, use its label for that role instead.
