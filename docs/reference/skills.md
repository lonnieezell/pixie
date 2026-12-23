# Skills reference

Every Pixie skill, what it does, what it needs, and what it changes. Type a skill as `/pixie:<name>`, followed by any arguments.

New to Pixie? Start with the [tutorial](../tutorial/first-issue-to-pr.md) instead.

## Summary

| Skill | What it does | Example | Needs | Claude can start it on its own? |
|---|---|---|---|---|
| `babysit` | Brings your open PRs to a mergeable state, oldest first | `/pixie:babysit` | `gh` | No |
| `break` | Beta-tests the running app from the outside, trying edge cases until something breaks | `/pixie:break` or `/pixie:break checkout` | `gh` to file issues (optional) | No |
| `bump` | Tries dependency upgrades in a throwaway worktree and reports what each would break, with patches | `/pixie:bump all` or `/pixie:bump zod` | Composer, npm/pnpm/yarn or Cargo; `gh` optional | No |
| `catch` | Turns Sentry and Coralogix errors into `needs-triage` issues | `/pixie:catch` | `gh`, a Sentry or Coralogix token | No |
| `checkup` | Audits the codebase for security, performance and bugs, scores it, and files issues | `/pixie:checkup` or `/pixie:checkup scores` | `gh` to file issues; `km` optional | No |
| `code-health` | Measures code health and guides refactoring | `/pixie:code-health did my changes make it worse?` | `km` | Yes |
| `create-verifier` | Writes a project skill that drives your app like a user | `/pixie:create-verifier` | — | No |
| `design-setup` | Catalogues the repo's design system for design work | `/pixie:design-setup` | — | No |
| `design-critique` | Critiques one screen of the running app from screenshots | `/pixie:design-critique /orders` | Node and Playwright, or a browser MCP; `gh` to file issues (optional) | No |
| `design` | Explores 2–4 design directions, renders and critiques them, then builds your pick test-first | `/pixie:design the order list` | Node and Playwright, or a browser MCP | No |
| `diagnose` | Finds a bug's root cause, proves it, then fixes it | `/pixie:diagnose checkout total is wrong` | — | Only when asked by name |
| `how` | Explains how part of the codebase works | `/pixie:how does authentication work` | — | Yes |
| `huh` | Restates Claude's last reply in plain language | `/pixie:huh` | — | No |
| `maintain-verifier` | Keeps a verification skill in step with the app | `/pixie:maintain-verifier` | `gh` | No |
| `pitch` | Audits a marketing page or a whole site against StoryBrand and other messaging methods, then reworks it | `/pixie:pitch /` or `/pixie:pitch site` | Node and Playwright, or a browser MCP; Python 3; `gh` to file issues (optional) | No |
| `plan-task` | Turns a PM task into a GitHub issue with a build plan | `/pixie:plan-task` + pasted task | `gh` | Yes |
| `poke` | Pokes at one section of an app for bugs and UX gaps | `/pixie:poke the file tree in the sidebar` | `gh` to file issues (optional) | No |
| `prune-tests` | Removes redundant tests in one area without losing coverage | `/pixie:prune-tests tests/Billing` | `gh`, coverage and mutation tools | Yes |
| `scout` | Checks whether a proposed feature is worth building, and gives a verdict and a size | `/pixie:scout let customers save carts` | `gh` to search issues (optional) | Yes |
| `scribe` | Audits and writes end-user help for non-technical readers, from one page to a full manual | `/pixie:scribe` or `/pixie:scribe export` | Python 3 | Yes |
| `setup` | Checks tools and maps Pixie's labels to your repo's names (optional) | `/pixie:setup` | `gh` for labels | No |
| `tackle` | Takes a `ready-for-agent` issue to an open PR | `/pixie:tackle 142` | `gh` | No |
| `tdd` | Builds a change test-first, red then green | `/pixie:tdd mode=bug #142` | — | Only when asked by name |
| `untangle` | Refactors a hotspot or a named area until it's clean | `/pixie:untangle src/Billing` | `km` | Yes |
| `vet` | Reviews someone else's PR and posts one review after you approve it | `/pixie:vet 142` | `gh` | No |
| `voice` | Finds the copy on a page or site that reads as generated, and rewrites it so it sounds like a person who knows the business wrote it | `/pixie:voice /` or `/pixie:voice site` | Node and Playwright, or a browser MCP; Python 3; `gh` to file issues (optional) | No |
| `walk` | Walks one user goal through the running app as a first-time user, and sorts what tripped them up | `/pixie:walk share a plan` or `/pixie:walk all` | A verification skill, Python 3; `gh` to file issues (optional) | No |

**Claude can start it on its own** means Claude may load the skill when your request matches, without the slash command. For example, asking "what should we refactor?" can load `code-health`.

- **No:** the skill only runs when you type it. These skills push code, change labels, post comments, or act on your last message, so they wait for you.
- **Only when asked by name:** `diagnose` and `tdd` run when you name them, or ask for a failing test first, or when `tackle` calls them. They don't start on ordinary coding requests.

For the labels, branches, and files each skill creates, see [Labels, branches, and files](labels-and-branches.md).

## babysit

Works through **your own** open pull requests in a repo one at a time, oldest first. PRs opened by anyone else, including bots, are never touched. For each PR, it:

1. Fixes merge conflicts.
2. Answers review-bot comments. It checks each claim against the code first, then fixes it or explains why not.
3. Gets CI green.

**Arguments (all optional):**

- `owner/repo`. Defaults to the repo in the current folder.
- A PR number to start at. It must be one of your PRs.
- How many PRs to handle. The default is 5.

**Before it starts:** your working tree must be clean. It stops if you have uncommitted changes, and it returns you to your starting branch when it's done.

**Limits:**

- It never merges, approves, or closes a PR. It never changes branch protection.
- It never resolves or argues with a human reviewer's comment. It also leaves alone any bot thread a human has commented in.
- It skips drafts.
- It handles at most two rounds of bot review per PR. Later bot comments go in the report.
- It waits for bot reviews only on PRs that a bot has reviewed before, or when `review.bots` in `docs/agents/pixie.json` names the bots to expect. It skips the second round if the first round pushed nothing.
- On a PR whose checks are still running, or that an expected bot hasn't reviewed yet, it waits for them before it starts.
- It stops and reports when a PR needs a human decision. Examples: a human asked for changes, or the fix would change behavior.
- It's safe to run again. It doesn't reply twice to a thread it already answered.

**Output:** a table of each PR's final state. The states are *Ready — awaiting approval*, *Ready*, *Waiting on human*, or *Blocked*.

## break

Beta-tests the running app like a thorough, mischievous user, and tries to make it fail. It works from the outside only: it uses the app, the verification skill and its feature map, and the user docs, but never reads the source to hunt for bugs. Every bug it reports comes with steps anyone can replay. `poke` is the sibling skill: it reviews one section from the code and the UI together.

**Argument (optional):** a scope. With none, it tests the whole app. With one, such as `checkout` or `file uploads`, it tests only that feature, or every feature that has that aspect. You can also name a kind of attack to focus on, such as input validation or concurrency.

**How it works:**

1. Picks a way to drive the app: the project's verification skill, then an app automation MCP server, browser automation, or computer use. Without a verification skill, it suggests `create-verifier`. With no way to drive the app at all, it stops.
2. Uses each feature normally once, to prove the happy path works, and writes a short test charter: inputs, saved state, multi-step flows and neighbouring features. For a whole-app run with more than about 8 features, it ranks them by risk and shows you the plan first.
3. Attacks each feature with what fits it from a catalogue of edge cases: hostile and boundary input, double submits, interrupted flows, sessions, persistence and cross-feature effects. It checks each saved result a second way, such as after a reload.
4. When something breaks, it reproduces it from a clean state, cuts the steps down, and tries the same attack in similar places.
5. Ranks findings from S1 (data loss, crash, security exposure, or blocked task) to S4 (polish), then stops any app it started.

**Limits:**

- It reports findings. It doesn't fix them or suggest code fixes.
- It only uses a local or disposable instance with its own test data, never production or real user data.
- It can't find bugs that only the code shows, such as a damaged data file or two slow requests racing. The report says so and points to `poke` or `checkup`.
- When the verification skill says two instances can run side by side, it may hand features to subagents, one instance each.
- Claude never runs this skill on its own. You must type `/pixie:break`.

**Output:** a report at `ai/break/<date>-<scope>.md`, with evidence in a folder beside it. If `.gitignore` doesn't already ignore `ai/`, it adds that line. Each finding has replayable steps, expected and actual results, how often it reproduced, other places it shows up, and evidence. The report ends with what held up, what it saw once but couldn't reproduce, what it didn't test, and features missing from the verifier's map.

**Follow-up:** it offers to file S1/S2 findings, or any you pick, as GitHub issues. Run `tackle` on those issues to fix them.

## bump

Works out what upgrading dependencies would break, before you do it. It tries each upgrade for real, in a throwaway worktree, and compares the results against a baseline run of your project's own checks. Supports Composer, npm, pnpm, yarn and Cargo.

**Arguments:** one or more package names, a `PACKAGE@VERSION`, or `all`. `all` covers every direct dependency with a newer version, plus transitive ones with a security advisory.

**How it works:**

1. Lists each package's locked and latest versions and runs the audit (`composer audit`, `npm audit`, `cargo audit`, or GitHub's advisory database). Upgrades that fix an advisory go first.
2. Groups packages that must move together, such as `react` with `react-dom`, and finds anything that blocks an upgrade.
3. Runs your checks on the current lockfile, then tries each upgrade alone. It resolves against the lowest PHP, Node or Rust version your project supports, not the one on your machine. When the latest is out of reach, it also tries the newest version that fits.
4. Reads the release notes across the whole version range, cites a source for every breaking change, and maps each one to `file:line`.
5. Probes what the checks can't show: it makes mechanical fixes in the trial to get past a failed build, and runs untested code on both versions to compare.
6. Applies every upgrade that passed alone together, and checks them once more.

**Limits:**

- It never changes your working tree, manifests or lockfiles, and never commits. You apply the patches.
- It stops if a manifest or lockfile has uncommitted changes.
- Trial installs download and run the new package versions, including install scripts and your tests, inside the temporary worktree.
- It lists codemods and upgrade scripts but never runs them.
- A test that replaces the package with a fake doesn't count as checking it.
- Claude never runs this skill on its own. You must type `/pixie:bump`.

**Output:** a report with a risk per upgrade (*blocked*, *needs work*, *low* or *safe*), each break's status (*confirmed*, *probed*, *predicted* or *cleared*), a recommended order, and what wasn't checked. Patches sit next to it: `ID.patch` for the manifest and lockfile, `ID-code.patch` for code fixes, and `combined.patch` for the upgrades that pass together. Everything goes to `ai/bump/DATE-HHMM/`. It adds `ai/` to `.git/info/exclude`.

## catch

Pulls recent production errors from Sentry and Coralogix and turns the real ones into issues `tackle` can fix. It shares `checkup`'s pipeline from merging onwards, so an error in code `checkup` already flagged lands on the same issue.

**Arguments (all optional):** `unattended` and `fix`, as for `checkup`.

**How it works:**

1. Fetches error groups from the configured sources over the `lookback` window, keeping those with at least `minEvents` events. It redacts emails, tokens, IPs and long secrets, and never fetches request data, headers, user data or breadcrumbs.
2. Maps each stack frame to a repo file. If the lines around the frame closest to the error changed since the error's release (or, without a release commit, if that file was committed after the error was last seen), it marks the report "possibly fixed" and doesn't file it.
3. Runs one read-only `error-triager` agent per report. It traces the frames into the current code and writes a finding with a walked failure path.
4. Sends every finding to the same fresh-context verifier `checkup` uses. A triager can't confirm its own finding, because the error text it read is untrusted. If the repo has a verification skill, it tries to reproduce each confirmed finding on a local instance of the app.
5. Files confirmed findings as `needs-triage` issues with the event and user counts. A recurring error gets a "still present" comment, at most once a week, instead of a new issue.
6. With `fix`, it proves eligible findings with a failing local test and queues them for `tackle`, within the weekly PR cap it shares with `checkup`.

**Setup:** set `catch.sentry.org` or `catch.coralogix.domain` in `docs/agents/checkup.json`, and `SENTRY_AUTH_TOKEN` or `CORALOGIX_API_KEY` in the environment. See [Turn production errors into issues](../how-to/turn-production-errors-into-issues.md) and [the catch settings](checkup-config.md#catch).

**Limits:**

- It never changes anything in Sentry or Coralogix. Resolving the error there is your job after the fix ships.
- A production error alone is never enough for auto-fix. It needs a reproduction test that fails locally.

Claude never runs this skill on its own. You must type `/pixie:catch`.

## checkup

Audits the codebase along three dimensions: security, performance and bugs. It keeps only the findings that survive an attempt to refute them, scores each dimension, and files confirmed high and critical findings as `needs-triage` issues in a form `tackle` can work from.

**Arguments (all optional):**

| Argument | Effect |
|---|---|
| none | Full audit of the whole repo |
| `scores` | Regression check. It audits only the shards that changed since the baseline, reuses the rest, and reports scores and deltas. It files nothing. |
| a path | Audits only that folder or file. It doesn't touch the baseline. |
| `unattended` | No questions. It audits only the shards that changed since the baseline (every shard on the first run), files issues and publishes the baseline. |
| `full` | With `unattended`, re-audits every shard. Unchanged code is otherwise never hunted again, so run it now and then. |
| `fix` | Also proves auto-fix candidates with a failing test and queues them for `tackle` |
| `permissions` | Audits nothing. It prints the exact allow rules an unattended run needs for the steps that write to GitHub. See [Schedule checkup and catch](../how-to/schedule-checkup-and-catch.md). |

**How it works:**

1. Splits the code into shards of up to 20 files, packing small neighbouring folders together, busiest first, and runs the repo's own audit and lint tools for leads.
2. Starts three read-only hunter agents per shard, one per dimension. Each finding must name a concrete failure scenario and quote its evidence.
3. Merges duplicates and findings with a shared root cause. A fresh-context verifier tries to refute each one (on Opus for findings that could be filed, on Sonnet for the rest), then sets its severity from a fixed rubric. If you turn on `liveVerify.checkup` and the repo has a verification skill, it also tries to reproduce each confirmed finding it will file in the running app, and adds what it saw to the issue.
4. Scores each dimension with a fixed formula and compares the scores with `docs/agents/checkup-baseline.json`. A new confirmed high or critical finding in code that changed since the baseline, or a drop larger than the threshold, counts as a regression. One found in unchanged code is reported as newly found instead.
5. Files issues, deduped by fingerprint against every earlier issue. A finding closed as not planned is never filed again. Security findings go to issues, private draft advisories, or the report only, depending on `securityFindings`.
6. Publishes the new baseline to a rolling `checkup/baseline` PR. When security findings don't go to issues (public repos, by default), the baseline keeps only their counts, never their locations or fingerprints.
7. With `fix`, it writes a failing reproduction test for each candidate in a throwaway worktree, and moves proven ones to `ready-for-agent`, up to `maxPrsPerWeek`.

**Output:** `ai/checkup/DATE-HHMM/report.md` with scores, confirmed findings, refuted findings and gaps, plus the filed issues and the baseline PR.

**Limits:**

- Shards it couldn't check are listed as gaps, never as clean. Their earlier findings carry over as stale, and the next run audits them again.
- It never merges, approves or closes anything, and it force-pushes only `checkup/baseline`.
- It can't start `tackle` itself. Run `/pixie:tackle N` for each promoted issue, or let the scheduled workflow do it.

Settings live in `docs/agents/checkup.json`. See [checkup and catch settings](checkup-config.md). For a walkthrough, see [Audit a codebase](../how-to/audit-a-codebase.md). To run it weekly, see [Schedule checkup and catch](../how-to/schedule-checkup-and-catch.md).

Claude never runs this skill on its own. You must type `/pixie:checkup`.

## code-health

Uses km to answer project-level questions about code quality. It picks a mode from how you phrase the request:

| You ask | What it does |
|---|---|
| "How healthy is this project?" | Gives an overall grade, the weakest areas, and the 5 worst files |
| "Did my changes make it worse?" | Compares your branch to the repo's default branch and judges only the files you changed |
| "What should we refactor?" | Ranks the top 5 hotspots and suggests a first step for each |
| "Refactor X" | Measures X, adds tests if needed, then refactors in small steps |

It skips `vendor`, `node_modules`, `target`, `dist`, `build`, `.next`, `writable`, and `storage`, the same folders the edit hook skips. It aims for every function to be at or under 15 cognitive complexity. Cognitive complexity is a score for how hard a function is to follow.

It also includes a refactoring playbook for PHP (CodeIgniter 4 and Laravel), TypeScript/React, and Rust.

## create-verifier

Writes a verification skill for the current project. A verification skill is a recipe an agent follows to start your app, use a feature the way a user would, and capture proof that it works. It works for any language or platform: web, CLI, desktop, API, and more.

**How it works:**

1. Studies the repo to learn how the app starts, how an agent can drive it, and what evidence it can capture. It asks you only what it can't find in the code.
2. Writes the skill to `.claude/skills/verify-<app>/`. The skill has sections to launch the app, check it's healthy, drive it, capture evidence, and clean up.
3. Writes a feature map: one file for each of the top 3–5 user-facing features, saying how to reach, drive, and prove each one.
4. Runs the new skill once from start to finish on one feature, and fixes what fails.

**Output:** a working, tested verification skill in your project. Other skills use it too: `tackle`, `diagnose`, `tdd`, `untangle`, `checkup`, `catch`, `poke` and `break` drive the app through it when one exists. See [Live checks](live-checks.md) to turn this off per skill.

Claude never runs this skill on its own. You must type `/pixie:create-verifier`. Run `maintain-verifier` later to keep it up to date.

## design-setup

Catalogues the design system a repo already has, so design work reuses it instead of inventing parallel components. It supports React (Vite, Next, Inertia), Laravel Blade (Bootstrap or Tailwind) and CodeIgniter 4. React Native, Vue and Livewire are listed but not supported.

**How it works:**

1. Detects the stack and picks the folders to scan.
2. Reads the tokens (Tailwind config or `@theme`, Bootstrap and SCSS variables, CSS custom properties), the components, the layout shells and the conventions the code follows.
3. Marks each component `preferred` or `legacy`. A `status:` line you write in the inventory's Annotations section always decides it. Otherwise it infers the status from names, `@deprecated` comments and recent use, and says why.
4. Finds markup repeated across views, with a canonical example, a count and a suggestion for a component to extract. It only suggests. It never refactors.
5. Sets the Baseline target from `browserslist`, or a Baseline line in `CLAUDE.md` or `AGENTS.md`. Otherwise it asks, with Widely available as the default.
6. Shows a summary, asks only what it couldn't work out, then writes the inventory.
7. Makes each offer once and records your answer in the inventory: run `create-verifier` if there's no verification skill; install Playwright and axe-core into `~/.cache/pixie/playwright`; if Modern Web Guidance is installed, add the Baseline target line to `CLAUDE.md`. If it isn't installed, it mentions it once. On a React, Laravel Blade or CodeIgniter 4 repo, it also offers the preview harness (below).

**Preview harness (React, Laravel Blade and CodeIgniter 4):** a preview renders one component (or, in Blade, a partial; in CodeIgniter, a view cell or partial) in every state of its **state matrix**, using fixture data, so `design-critique` can check states a live page rarely shows. Every preview must declare all six states:

| State | Shows |
|---|---|
| `empty` | No data |
| `single` | Exactly one item |
| `typical` | A realistic amount of data |
| `overflow` | Too much: many items, long names, large numbers |
| `error` | The failure state |
| `loading` | The pending state |

A preview missing any of them is rejected. A preview can add **interaction states**, such as an open menu: steps (`click`, `fill`, `press`, `hover`, `waitFor`) replayed on one of its states before the screenshot, at desktop width or the widths it names (a mobile nav at 390). It can also add more states, such as `disabled`, which are captured too.

If you accept the offer, previews are kept and committed. With Storybook, they're stories, and no route is added. Without Storybook, it adds a dev-only `/__preview/<slug>?state=<name>` route, then proves a production build doesn't serve it: the code is left out of the build, or the URL returns 404. If you decline, `design-critique` builds the same structure (a stories file, or the route) for one run and removes it afterwards, checking `git status` is back to how it was. On Next, a preview URL returns 404 in production but its code is still compiled. With Vite and Inertia, the preview code is left out of the build. On Laravel Blade, there's no Storybook option: `routes/web.php` loads the route only when `APP_ENV` is `local`, so it returns 404 in every other environment, and each preview (`resources/previews/<slug>.php`) renders inside the app's real layout, with its Bootstrap or Tailwind CSS. On CodeIgniter 4, there's no Storybook option either: `app/Config/Routes.php` registers the route only when `ENVIRONMENT` is `development`, so it returns 404 in production and doesn't exist in `testing`, and each preview (`app/Previews/<slug>.php`) renders a view cell or partial inside the app's real layout. The debug toolbar is kept out of the screenshots.

Fixtures come from the app's own factories when it has them (JS builders, Laravel model factories with `make()`, or a CodeIgniter model's `fake()` method through `Fabricator::make()`), otherwise they're written by hand. They match the props or API resources production passes. They never use real data, and seeders are never run. A Blade or CodeIgniter preview can't touch the app's databases: the harness stops queries through the query builder or a model while the preview renders (the reference lists the few it can't) and shows the query as the error, which catches a `create()` before it writes anything.

If it finds no tokens and no components, it offers to write a minimal token set for you.

**Rerunning it:** it checks what changed since the commit recorded in the inventory, in the scanned folders only. It refreshes just the entries for changed files, and reports what it added, updated or removed.

**Limits:**

- It never changes the `Annotations` or `Rubric overrides` sections. They're yours.
- It never edits `CLAUDE.md`, writes a token file, adds the preview route or installs anything without your yes.
- Playwright goes into Pixie's own cache, never your repo's `package.json`.
- The inventory matches a commit, so uncommitted changes in the scanned folders stop it until you commit them.

**Output:** `docs/agents/design-system.md`. Commit it.

Claude never runs this skill on its own. You must type `/pixie:design-setup`.

## design-critique

Gives a ranked, evidence-backed critique of one existing screen, judged from screenshots of the running app. Name a route, a URL or a component, plus any states you want checked ("with the menu open").

**How it works:**

1. Gets the app running. With a verification skill, its Launch, Doctor, sign-in and Cleanup sections run the app, unless `liveVerify.design` is `false` (see [Live checks](live-checks.md)). Otherwise it recommends `create-verifier`, then uses the launch fallback from the design inventory, or a command you confirm.
2. Captures the screen at 390 and 1280 wide, in each state you named, plus 1–2 neighbouring screens for comparison. Screenshots are never wider than 1280px. A component in a React repo, a component or partial in a Laravel Blade repo, or a view cell or partial in a CodeIgniter 4 repo, is captured from its preview instead (see the preview harness under `design-setup`): every state at 1280 wide, plus `typical` and `overflow` at 390. It writes the preview if there isn't one.
3. Runs two scripted gates: axe accessibility checks on every screenshot, and a check for raw hex colours and Tailwind arbitrary values (`text-[#333]`) in the files that render the screen. The inventory's token files are skipped.
4. Hands the screenshots to the `design-critic` agent, with the rubric and the inventory's house rules. The critic never sees the code.
5. Keeps only findings that cite a rubric item, a screenshot, a state and a width with a concrete observation. It drops vague ones, and suppresses any finding for a rubric item your overrides drop.
6. Saves a dated report and asks once what to do: fix the top few, file them as issues, or leave them.

**Rubric:** the core rubric ships with the skill (layout, hierarchy, type, colour, consistency, states, interaction, content). If the `frontend-design` or `web-design-guidelines` skills are installed, their checks are added. Your inventory's `## Rubric overrides` win: a ``- drop: `ID` `` line suppresses findings for that item, and any other line is a house rule the critic follows.

**Capture tools:** Playwright and axe-core, in Pixie's own cache at `~/.cache/pixie/playwright`, the same install `design-setup` offers. It asks before installing them, and never touches your repo's `package.json` or lockfile. It checks they're unchanged after capture. With no Node, it uses a connected browser MCP, without the axe gate. With no browser at all, it says visual critique is unavailable and stops.

**Limits:**

- Nothing is edited or filed until you choose, except a missing preview for a React, Blade or CodeIgniter component, which it writes before capture. Fixes to CSS and tokens are made directly. Behaviour changes go test-first, the way `design` builds its winner.
- It critiques what's on screen. It can't judge behaviour it can't capture as a state.
- Filing needs `gh`.

**Output:** `docs/design/critiques/YYYY-MM-DD-SLUG.md`, with screenshots in a folder beside it. The first run asks whether to gitignore the screenshots, and records your answer in the inventory.

Claude never runs this skill on its own. You must type `/pixie:design-critique`.

## design

Explores 2–4 design directions for one component, section or page, renders each in your running app, and lets you pick with screenshots and critiques in front of you. Name what to design, and ask for a wildcard if you want one: `/pixie:design the order list, with a wildcard`. Works on React, Laravel Blade and CodeIgniter 4 apps.

**How it works:**

1. Checks the design inventory is fresh, and refreshes it if the scanned files changed. With no inventory, it runs a quick version of `design-setup` first.
2. Frames the work: who uses the screen, for what task, with which data, next to which screens. It prints a short summary of the frame, so you can stop or correct it before the brief.
3. Writes a text brief: 2–4 named axes (such as `Density: compact ↔ roomy`) and the directions placed on them, each built from catalogued components, with a one-sentence trade-off. A component, or a section of a screen, gets 2 directions and a page gets 3, up to 4 if you ask. A wildcard that breaks a house convention appears only when you ask for one. **It stops here until you approve the brief.**
4. Builds each direction as a preview, with the full state matrix and the same fixtures in each, using the inventory's preferred components. A new component needs a stated reason the catalogued ones didn't fit.
5. Captures each direction and runs blocking gates: zero axe violations, no raw hex colours or arbitrary values, and no new component that duplicates a catalogued one or lacks a reason. A direction can't move on until its gates pass.
6. Runs one `design-critic` per direction, in parallel, each seeing only its own screenshots, the neighbouring screens, the rubric and the direction. No code. It fixes serious findings within each direction, for 2 rounds at most.
7. You pick one direction, ask for a blend, or send it back to the brief.
8. Deletes the losing directions' code.
9. Builds the winner into production code test-first, one behaviour test per state (through `tdd`, or a short red-green loop without it). A catalogued component always wins over a Modern Web Guidance suggestion. Then it captures the result and has the critic report drift from your pick.
10. Writes a dated decision record, including the production files, tests and drift.

**Capture tools:** the same as `design-critique`, and the same fallbacks.

**Limits:**

- Direction code lives in a `previews` folder of its own (for Blade, `resources/views/components/previews/`, where Blade can find it). `design-setup` skips those folders, so preview code is never catalogued as one of your components.
- With no permanent preview harness, it offers to install one so the winner's preview can stay. Otherwise the preview is removed with the temporary harness.

**Output:** the winner's production code and its tests, `docs/design/decisions/YYYY-MM-DD-SLUG.md` with screenshots in a folder beside it, and the winner's preview. The first run asks whether to gitignore the screenshots, and records your answer in the inventory.

Claude never runs this skill on its own. You must type `/pixie:design`.

## diagnose

Finds the root cause of a bug or a slowdown before fixing anything. First it builds a feedback loop: one fast command that fails on this bug. Then it shrinks the repro, tests its ranked guesses (usually three to five), and confirms the cause with real evidence. The fix goes through `tdd`.

**Argument:** the bug report or an issue reference, such as `/pixie:diagnose #142`. Add `mode=diagnose-only` to stop at the cause with no fix.

**Safety:**

- It runs loops and probes only against local or test environments. It asks before read-only checks on a shared or staging system, and it never writes to production.
- It keeps its scripts and harnesses in a temporary folder outside your repo.
- It removes all debug code before the fix, so none of it gets committed.
- Before `git bisect`, it requires a clean working tree, and it always resets bisect afterwards.

If the repo has a verification skill, it uses it to drive the app for the feedback loop and the final re-check.

**Output:** a verdict of *FIXED*, *DIAGNOSED*, *NOT REPRODUCED*, or *INCONCLUSIVE*, with the evidence behind it. Secrets are redacted.

## how

Explores the codebase and explains how a part of it works. It writes for a senior engineer who is new to that part of the system. You get a working picture of the pieces, how data moves between them, and why it's built that way. It is not a line-by-line tour.

**Argument:** your question, such as `/pixie:how are background jobs retried`.

**Output (about 400–900 words):**

1. A short version.
2. The main parts, with file paths.
3. How a request flows through them, sometimes with a diagram.
4. Why it's built this way.
5. Things that are easy to get wrong.
6. Which files to read first.

## huh

Restates Claude's last reply in plain words, without jargon. Use it when a reply is hard to follow.

Claude never runs this skill on its own. You must type `/pixie:huh`.

## maintain-verifier

Keeps a verification skill made by `create-verifier` in step with the app. Apps change, and the feature map goes stale. Run this from time to time to catch that.

**How it works:**

1. Finds the project's verification skill, and fixes missing or dead entries in its feature map.
2. Starts one read-only subagent per feature. Each one reads the source and flags places where the map no longer matches the code.
3. Drives every feature in the live app at least once, even if the source looked fine.
4. Sorts each problem into one of three kinds:
   - *Doc drift:* the map is wrong. It fixes the map.
   - *Harness gap:* the app works, but the skill can't drive it. It fixes the skill.
   - *Product gap:* the app itself is broken. It reports this to you and leaves the app code alone.

**Limits:**

- It only edits the verification skill's own folder. It never changes product code.
- It opens at most one PR per run.

**Output:** one of three results. *Clean* means nothing needed fixing. *Changed* means it opened one PR of tested fixes. *Blocked* means it couldn't finish, and it says why.

Claude never runs this skill on its own. You must type `/pixie:maintain-verifier`.

## pitch

Checks whether a marketing page makes its case to the visitor it's meant for, and makes it better.
- **The backbone is StoryBrand (SB7):** the customer is the hero, the brand is the guide, and the page has to pass the grunt test. Within about 5 seconds, a visitor should be able to say what you offer, how it makes their life better, and how to get it.
- **Other methods fill the gaps StoryBrand leaves:**
  - positioning (April Dunford, Geoffrey Moore, the competitor swap test);
  - proof and risk (Copyhackers, Jobs to Be Done, MECLABS);
  - line-level copy (Harry Dry, readability);
  - focus and friction (LIFT, MECLABS);
  - fit to the visitor's awareness level (Eugene Schwartz) and to B2B buying groups (Gartner).

None of these methods has controlled evidence that it raises conversion, so the report says which lens a change improves, never that it will lift conversion.

**Argument:** a route or URL (`/`, `/pricing`), `site` for the whole site, or `resume` to carry on a site run that stopped.

**How it works:**

1. Reads `docs/agents/pitch.md`: the audience, each page's goal, traffic source and awareness level, competitors, customer words and verified facts. If it's missing, it drafts it from the repo and the site, and asks you to confirm.
2. Captures the page as a visitor sees it: the first screen at 390 and 1280 wide, and the full page. It also extracts the text, buttons, links, images and form fields in reading order. A script measures the reading grade, filler words, CTA labels and where they repeat, and form fields.
3. A `pitch-critic` subagent, which sees only the screenshots, the text and the context, rates about 50 checks across seven lenses: first impression, story, positioning, proof and risk, copy, focus and friction, and fit. A script turns the ratings into a 0–10 score per lens and a pass or fail for the grunt test. The critic also fills in the BrandScript and positioning statement the page implies, gaps included. A copy finding must quote the page exactly, or it's thrown away.
4. Maps each finding to the file and line its words live in.
5. Writes 3–5 rewrite variants for each weak slot (the headline, a CTA, the plan section…), each from a different method's angle. A script drops variants that use filler words, break the slot's word limit, or use a number that isn't in the page or your verified facts. A `pitch-judge` subagent then scores the rest, plus the current copy, blind. The winner is the candidate that ranks first on the most lenses, among those the judge says fix the finding and that don't repeat an earlier slot's winner. If the current copy wins, the report says to keep it. Fixes with only one right text, such as one CTA label everywhere, are listed as direct fixes and skip the contest.
6. Writes the report, then asks once whether to fix, file or leave the findings.

For a whole site, it reads the sitemap (or the routes, or the nav), sorts pages into key pages (home, product, pricing, about, landing and role pages, at most 10) and light ones (blog, docs, legal), and asks you to confirm. Key pages get the full audit. Light pages get a first-screen capture. A site-level critic then checks that the pages tell one story: the same message and CTA, no contradicting numbers, and product pages that fit the brand's story. Progress is saved, so `/pixie:pitch resume` picks up where it stopped.

**Limits:**

- It judges what visitors see. With no way to capture the page (no Playwright and no browser MCP), it stops. It never judges from the code alone.
- Rewrites use only facts from the page or your context file. Anything else becomes a `[placeholder]` for you to fill in.
- Pages taller than 12,800px are cut off for the screenshots, and the report says so.
- Claude never runs this skill on its own. You must type `/pixie:pitch`.

**Output:** `ai/pitch/<date>-<slug>/report.md`, with the screenshots and the run's JSON beside it. If git doesn't already ignore `ai/`, it adds that line to `.gitignore`. The report has:
- the grunt test, and what a stranger would say the page offers;
- the seven lens scores;
- the BrandScript and positioning the page implies;
- the findings ranked S1 to S4, each with its source file and line;
- the winning rewrites, with every candidate's scores;
- the structure changes.

A site run writes `ai/pitch/<date>-site/report.md`, linking each page's report.

**Follow-up:**
- **Fix** is a full rework. It applies the winning rewrites and builds or reorders sections with your existing components, leaving `[placeholder]`s for facts only you can supply. Then it runs your checks and re-captures the page, and a fresh critic scores it again. The report gets a before-and-after table that lists any check that got worse. It doesn't commit.
- **File** opens one issue per finding you pick.
- **Leave** keeps the report.

## plan-task

Turns a product manager's task description into a short implementation plan. Then it posts the plan as a GitHub issue. It works out the open questions the task leaves unanswered and copies patterns from the closest existing feature. If the task reports a bug with an unknown cause, it writes a bug report instead of a plan, so that `tackle` diagnoses the bug instead of guessing a fix.

**How to use it:**

1. Run `/pixie:plan-task` and paste the task text, either with the command or in your next message. Or name an existing issue, such as `/pixie:plan-task #42`, to plan from it.
2. Claude replies with a one-line summary of what the task asks for. If it misread the task, say so now.
3. If the text has no ticket ID, Claude asks for one once. Type the ID, or pick "No ticket".
4. Claude checks open issues and PRs for the same work. If an issue already covers the task, it asks whether to go on.
5. Claude shows you the draft title and body, then asks everything in one prompt:
   - Each open question, with its own default as the recommended answer. If there are more than two, or it suggests a split, those come first in a prompt of their own.
   - Whether to post the draft or change something first. If you named a source issue, you also choose between writing the plan into that issue and creating a new one that links it. A split always creates new issues.
   - Whether to label the issue `ready-for-agent` so `tackle` can pick it up. The default is no.
6. If you ask for a change, or pick an answer other than the default, Claude revises the draft and asks for your approval again.
7. Claude posts the plan and replies with the issue URL and the `tackle` command to run next. If you named a source issue, Claude removes `needs-triage` from it.

**Limits:**

- It writes no code. It stops once the issue exists.
- It adds only the `ready-for-agent` label, and only if you say yes. On a source issue, it removes `needs-triage`, and replaces the title and body only if you chose to update it. It never closes it. It adds assignees, milestones, or other labels only when you ask.
- If a plan needs more than about five build steps, it offers to split it into several issues, one PR each.

## poke

Pokes at **one** section of an app the way a curious, impatient user would, and sees what breaks. A section is a feature, screen, or group of components, such as the file tree or a settings panel. It looks for three kinds of problems:

1. Bugs in the code.
2. Expectation gaps. These are places where the app doesn't do what users of similar apps try by reflex. For example, a file tree that ignores the arrow keys, when VS Code and Finder both support them.
3. Problems that only show up when you use the running app.

**Argument:** the section, as a path, a feature name, or a description. You can also name apps to compare it against.

**How it works:**

1. Finds the section's code and the kinds of components it uses. Then it picks reference apps that set user expectations for each one, and builds a checklist of what users will try.
2. Picks the best way to drive the running app: the project's own verification skill (such as one made by `create-verifier`), an app automation MCP server, browser automation against the dev server, computer use, or code only. With a verification skill, it drives every entry point the feature map lists for the section.
3. Runs three passes. Two read-only subagents check code correctness and expectation gaps in the background. Meanwhile, Claude uses the live app in your conversation.
4. Merges the findings and checks each one. Findings it can't confirm go to a separate list of unconfirmed leads. It ranks the confirmed ones from S1 (data loss, crash, or blocked task) to S4 (polish). A gap from a reference app counts only if users hit it in one of the section's main tasks. Then `pixie:audit-verifier` tries to refute each S1 and S2 finding. Poke drops the ones it disproves, unless they were seen in the live app. Then it stops any dev server or app it started.

**Limits:**

- It reports findings. It doesn't fix them.
- It doesn't take destructive actions on real user data. It uses a test workspace, and asks if none exists.
- With no way to drive the app, it reviews code only and marks live-only problems as *suspected*.
- Claude never runs this skill on its own. You must type `/pixie:poke`.

**Output:** a report at `ai/poke/<date>-<section>.md`, with screenshots in a folder beside it. If `.gitignore` doesn't already ignore `ai/`, it adds that line. The report starts with a verdict (solid, solid with small gaps, or needs work) and a short summary. Then it has one entry per confirmed finding, grouped by severity. Each entry says where the problem is, what happens, what users expect, the evidence, and a suggested fix. It ends with the unconfirmed leads, a list of missing features users will look for, and a list of what it couldn't check. A section in good shape can get a report with no findings at all.

**Follow-up:** it offers to file S1/S2 findings, or any you pick, as GitHub issues. Run `tackle` on those issues to fix them.

## scout

Checks a feature idea before anyone plans or builds it, and tells you whether it's worth doing. It reads the code the feature would land in, looks at the screens it would change in the running app, and comes back with a verdict, a size, risks and suggestions. It judges fit and cost. It tells you when the answer depends on value it can't see from the code, such as how many users want the feature.

**Argument:** the feature, in your own words, or an issue such as `#42`. Claude may also start it on its own when you ask whether something is worth building.

**How it works:**

1. Restates the feature in one line. If the request has two readings that would change the verdict and the code doesn't settle it, it asks which one you mean.
2. Reads the code: whether the feature already exists in part (a button with no handler, an unused column), the closest existing feature to copy, and what's missing that the feature would need. If `gh` is signed in and the repo has a GitHub remote, it also searches open issues and PRs.
3. Looks at the UI in the running app, choosing a way to drive it in the same order as `poke`, and saves a screenshot or two. Where it can, it tries the change in the browser without code, such as flipping a theme attribute.
4. If an open technical question could change the verdict, it offers a **spike**: the smallest code that answers it, in a throwaway worktree outside your repo. It keeps the diff and deletes the worktree. For a question about the UI's shape, it recommends `/pixie:design` instead.
5. Gives one verdict and a size (S, M or L), then stops everything it started and restores any tracked file that starting the app changed, such as a lockfile.

**Verdicts:**

| Verdict | Means |
|---|---|
| Go | It fits, the cost matches the idea, and nothing blocks it. |
| Go, with changes | Worth doing in a different shape: smaller, reusing something, or split. A missing foundation that can be built as the first slice of the same work lands here. |
| Not yet | Something outside this feature has to happen first, such as a separate project, a decision, or work already in progress. |
| Don't | It already exists, something else covers the need, or the cost far outweighs the idea. |

**Limits:**

- It builds nothing that stays. A spike runs only if you say yes, and asks before installing any dependency.
- It asks before starting your app with a command it hasn't seen work, and never uses real user accounts or data without asking.

**Output:** a report of about two minutes' reading at `ai/scout/<date>-<slug>.md`, with screenshots and any spike diff in a folder beside it. If `.gitignore` doesn't already ignore `ai/`, it adds that line.

**Follow-up:** on a Go, it offers to hand the feature to `plan-task` in the shape it recommends. On Not yet, it names what has to happen first.

## scribe

Audits, plans and writes the help pages your app's users read. It writes for writers and creative people: smart, not technical, often mid-task and worried about losing work. It explains complex topics such as sync, export formats and Markdown without watering them down. It works on one page, one feature, or a full manual for a large desktop app.

**Argument (optional):** a feature or screen (`export`, `the Inspector`), a page to write or rewrite, or `continue` to resume a large run. Say "go ahead" to skip waiting for approval of the plan. Claude may also start it on its own when you ask for help pages.

**How it works:**

1. **Finds the user-docs folder.** It classifies each candidate folder as user-facing or developer-facing from its contents. If there's more than one candidate, or none is clearly for users, it asks which to use and recommends one. It never writes user pages into a developer docs folder.
2. **Reads the code.** It builds an inventory of the app's real button, menu and error text, so it never invents a label. It asks about anything the code doesn't settle.
3. **Audits** what exists: missing page types, pages organised by panel instead of by goal, jargon, stale labels, missing warnings, and features with two names in the app.
4. **Proposes a doc map** (concept pages first, then tutorials and how-tos, then reference and troubleshooting) and waits for your approval.
5. **Writes** each page from a template for its type. A bundled linter checks sentence length, steps, labels, warnings and AI-writing tells. Fresh reviewer subagents then read key pages as a new user would.

**Large runs:** a plan of more than about 40 pages runs in phases. First come the index, getting started, concepts and glossary. It stops once so you can check the voice before the rest copies it. Recovery pages follow, then the remaining areas, written by subagents a few at a time. Progress is saved in `docs/agents/scribe-map.md`, so `/pixie:scribe continue` picks up in a later session.

**Limits:**

- It can't take screenshots. It leaves image references with alt text and lists the ones a person needs to capture.
- It never changes app code. Confusing or inconsistent labels in the app go in the report as findings.
- It never moves, renames or deletes existing pages without asking.

**Settings:** `docs/agents/pixie.json`, key `userDocs`: `folder` (where user pages live), `format` (`markdown`, or a site generator such as `mkdocs` or `docusaurus`) and `desktop` (`true` for a mouse-and-keyboard app, so pages say "click"). It records them on the first run.

**Output:** pages in the user-docs folder, and a report with the audit, plan, open questions and app findings at `ai/scribe/<date>-<scope>.md`, beside the label inventory. Chat replies stay short and point to the report. If `.gitignore` doesn't already ignore `ai/`, it adds that line.

## prune-tests

Shrinks the tests for **one** area of a large suite without weakening them. It never works on the whole suite at once.

**Argument:** the area to prune, such as a folder, module, or namespace. If you leave it out, Claude asks.

**Safety rules.** After pruning, all three of these must hold for the area:

1. All of the area's tests pass.
2. Line and branch coverage doesn't drop.
3. The mutation score doesn't drop.

If any check fails, Claude puts back the tests that caused it.

**Before it starts:** your working tree must be clean. The `prune-tests/<area>` branch must not exist yet, locally or on the remote.

**Supported stacks:**

| Stack | Coverage | Mutation tool |
|---|---|---|
| PHP | pcov or xdebug | Infection |
| TypeScript / JavaScript | v8 or istanbul | Stryker |
| Python | coverage.py with test contexts | mutmut |
| Rust | cargo-llvm-cov, one run per test | cargo-mutants |

Rust coverage runs once per test, so keep Rust areas small. mutmut and cargo-mutants usually don't record which test caught each mutant, so the "only test that catches a mutant" rule can't be applied there.

**How it works:**

1. Creates a `prune-tests/<area>` branch from the remote default branch and records a baseline, including the starting commit.
2. Sorts tests into groups: covered by another test, testing library behavior, near-duplicates, mock-only, trivial, or too fine-grained. If `km` is installed, `km dups` gives a first list of near-duplicates. Mock-only and fine-grained tests are judged by the same rules `tdd` uses for writing tests.
3. Shows you the risky changes and waits for your approval.
4. Makes one commit per group, then checks the safety rules again. When two tests cover the same lines, it deletes only one of them, and it never deletes the test that covers a deleted one.
5. If a check fails, it puts back the tests responsible, at most twice. After that it asks you whether to keep trying, accept the listed drops, or reset to the starting commit.
6. Reports the results and the branch name, and offers to push it and open a PR. It can also file the tests that need a human as GitHub issues, and asks whether to label them `ready-for-agent`.

Some tests are always kept by default. These include bug-fix regression tests, the only test covering a line, the only test that catches a mutant, and tests for security, auth, money, data loss, or migrations. Regression tests include those named the way `tdd` names them, such as `testIssue142...`, and those added in `fix(#142): ...` commits.

**Commits:** your repo's convention. If it has none, `test(<area>): ...`. A tool it installs gets its own commit first.

**Unattended mode.** Put "unattended" in the prompt for scheduled or automated runs. In this mode, Claude:

- Picks the area itself.
- Never asks questions.
- Applies only low- and medium-risk changes.
- Opens a PR with the results. If it can't restore the safety rules, it resets the branch to the starting commit and opens no PR.
- Needs the automation to allow `git switch`, `git add`, `git commit`, `git reset`, `git push`, and `gh pr create`. The skill pre-approves only read-only commands, so without these the run stalls on a permission prompt.

## setup

Sets up the current repo for Pixie. It's optional: without it, every skill uses the default labels.

**How it works:**

1. Checks `gh` sign-in, your access to the GitHub repo, and whether `km` is on the PATH. It tells you how to fix anything missing, but installs nothing.
2. Asks whether to keep the default labels. If you say no, it asks for a label for each of the five roles. It points out existing labels that look like a match.
3. Shows you the draft of `docs/agents/pixie-labels.md`, then writes it.
4. Creates any chosen label the repo lacks, with a color and a description.
5. Looks for review bots, such as CodeRabbit, on recent PRs, and asks which ones to expect on every PR. Then it asks whether `tackle` should hand each PR it opens to `babysit`. It saves both answers under `review` in `docs/agents/pixie.json`.
6. Offers to run `km init` if there's no `.kimun.toml`, and `/pixie:create-verifier` if there's no `verify-*` skill. If the repo has a UI and no design inventory, it mentions `/pixie:design-setup`.

**Output:** `docs/agents/pixie-labels.md` and the `review` key in `docs/agents/pixie.json`. Commit both. `tackle`, `plan-task`, `poke` and `prune-tests` read the labels file. When it's missing, they use the default labels. `babysit` and `tackle` read the `review` settings:

| Key | Default | Meaning |
|---|---|---|
| `review.bots` | `[]` | Logins of review bots to expect on every PR, such as `coderabbitai`. `babysit` waits for their review even on a PR they haven't reviewed yet. |
| `review.babysitAfterTackle` | `false` | `tackle` runs `babysit` on each PR it opens, in a fresh context, and reports where the PR ended up. |

**Limits:**

- It never passes `--force` to `gh label create`, so it doesn't change labels you already have.
- It never renames, removes, or deletes labels. If you change a mapping, the old label stays on its issues. Setup lists those issues for you.
- Without `gh` or write access, it writes the file but creates no labels.
- It needs a GitHub repo for the label steps.

Claude never runs this skill on its own. You must type `/pixie:setup`. See [Set up a repo for Pixie](../how-to/set-up-a-repo.md).

## tackle

Takes one GitHub issue from `ready-for-agent` to an open pull request. It:

1. Picks the issue. With no number, it offers the oldest ready issues. If an earlier branch or PR exists for the issue, it asks whether to continue from it.
2. Creates an `agent/<number>-<slug>` branch from the remote default branch, then claims the issue with the `agent-working` label.
3. Rates the issue's difficulty and risk, and picks a route: `diagnose` for a bug with an unknown cause, `implement` (through `tdd`) for everything else.
4. Does the work, then runs lint, simplify, and code review. Two of simplify's four review agents (simplification and efficiency) run on Sonnet to save usage, and your session's model decides which suggestions to apply. The reuse agent counts existing copies of repeated code. A third copy gets extracted in its own commit, or listed in the PR if the cleanup reaches well beyond the issue. After code review, one agent checks for the two things review bots flag most: tests that would still pass if the behaviour broke, and docs or prompts the change left out of step. It also flags new comments that narrate the code or excuse a workaround, which `tackle` is told not to write: it fixes the workaround or lists it in the PR instead. High-risk issues also get a security review. If the repo has a verification skill, it then drives the changed features in the running app.
5. Opens the PR and swaps the label to `agent-pr`. If `review.babysitAfterTackle` is on (see [setup](#setup)), it then runs `babysit` on the PR in a fresh context and reports where the PR ended up.

**Arguments (optional):** an issue number, such as `/pixie:tackle 142`, and `unattended` for scheduled runs. With `unattended`, it needs a number and never asks: wherever it would ask, it stops before claiming the issue and says why.

If the issue has a reproduction test from `checkup` or `catch`, it uses that test as the start of its regression test.

**The PR body** covers why, what changed, merge risk, before-and-after evidence, and what to look at closely. Ratings and review details go in a collapsed block at the end. The merge risk section has three lines:

- **Door:** `two-way` if reverting the PR a week after release would fully undo it, `one-way` if it wouldn't. A one-way door also says what can't be undone, how to recover, and what to check before merging. When Claude isn't sure, it says `one-way`.
- **Blast radius:** what could break, and for whom.
- **Safe because:** the one fact the change's safety depends on, and what proved it, or `Unproven`.

**Before it starts:** your working tree must be clean, and you need write access to the repo.

**Limits:**

- It handles one issue per run. It never merges, approves, or closes anything.
- Commits and the PR title use conventional commits that reference the issue, such as `fix(#142): ...`.
- The PR body links the issue with `Fixes #142` for a bug or `Closes #142` for a feature. If the issue has a `**Source:**` ticket line from `plan-task`, the body links that ticket with the same word, such as `Fixes ABC-123`.
- It treats only comments from the issue author and repo members as part of the spec.
- It runs the full test suite once, at the end, and the whole suite must pass. It fixes failures the change didn't cause too, and lists them in the PR.
- It doesn't wait for CI. Run `babysit` afterwards to get the PR green.
- If it gets stuck or you interrupt it, it comments on the issue and labels it `agent-blocked`.

## tdd

Builds a change test-first in small slices. For each slice, it predicts how the test will fail, watches it fail for that reason, then writes the least code to pass. It runs only the tests related to the change, not the whole suite.

**Argument:** a bug, a feature, or an issue reference. Add `mode=bug` or `mode=feature` to set the mode yourself.

**How it writes tests:**

- It adds a case to an existing test or data provider when one fits, before writing a new test.
- A bug fix's regression test is named after the issue and the behavior, such as `issue_142_rejects_checkout_when_cart_is_empty`.
- It commits only the files each slice changed, so your other uncommitted work stays out. Secrets in failure output are redacted before they go into commit messages.
- Run directly on the default branch, it asks before the first commit.

**Where it puts code:** before coding, it looks for a class or helper that already owns the job, then says what it extends or why the code is new. If the change would add a third copy of the same logic, it extracts a shared version first, in a separate commit. If that reaches well beyond the task, it lists the copies as a follow-up instead.

When a test isn't practical, it falls back to another check that fails before the fix and passes after. If the repo has a verification skill, it uses that to drive the app for the check.

**Output:** evidence for each slice: the failing run, then the passing run. It also lists any tests it skipped and why, and any existing tests it changed.

## untangle

Drives the `code-health` refactor loop. It decides what to refactor and when to stop.

**Modes:**

- `/pixie:untangle` with no arguments: Claude picks the best hotspot itself and refactors it without asking.
- `/pixie:untangle <target>`, such as `the sidebar code` or `UserController`: Claude finds every file in that area and refactors until it's clean.

**Before it starts:**

- It needs a clean working tree. If you have uncommitted changes, it stops and asks. It never stashes or discards your work.
- If you are on the default branch, it creates `untangle/<short-slug>`.
- It runs your tests, linter, and type checker once for a baseline.

**Limits:**

- It commits after each green step, so you can revert any step on its own.
- It never changes public APIs, routes, database schema, config keys, event names, or output formats.
- It never weakens or skips tests, and it never loosens thresholds.
- It never pushes, opens a PR, or merges. You review the branch.
- It stops when the code is clean, when only truly needed complexity is left, after two passes with no progress, or after about 25 steps.
- If the repo has a verification skill, it drives the changed features in the running app at the end, and reverts any step that changed their behavior.

## vet

Reviews **one** pull request written by someone else. It focuses on what reading the diff misses: changes that should be there but aren't, tests that don't test the change, gaps between the linked issue and the code, and code outside the diff that the change breaks.

**Argument:** a PR number, or the URL of a PR in the current repo.

**How it works:**

1. Reads the PR, its linked issues, CI results and existing review threads. It writes down what the change should do in its own words, without quoting the PR.
2. Asks an agent that hasn't seen the diff to predict which files and symbols a complete change would touch. Then it compares that prediction to the PR. Predicted files the PR didn't touch may be missing changes. Changed files nobody predicted may be scope creep.
3. Checks out the PR's exact head commit, detached. It runs locally only the build, lint and test steps CI didn't already run.
4. Has an agent find code outside the diff that uses what changed, and whether the change breaks it.
5. Runs the PR's new tests against the base branch. A new test that passes without the change doesn't test it. It also looks for weakened assertions in existing tests, and new code paths no test reaches.
6. Runs the `checkup` hunters (`audit-bugs`, `audit-security`, `audit-performance`) on the changed files. Meanwhile, Claude checks authorization, deploy and config edges, and changes hidden inside renames, lockfiles and new dependencies.
7. Sends each finding to `audit-verifier`, which tries to refute it without seeing how it was found. If you agree, `audit-prover` writes a failing test for each high or critical finding.
8. Drafts the review and suggests a verdict, then shows it to you.

**Questions it asks you:** whether to run code from a fork whose author isn't a collaborator, whether to continue when the PR changes Claude config files (`CLAUDE.md`, `AGENTS.md`, `.claude/`, `.mcp.json`, `.envrc`), whether to install changed dependencies, and whether to prove blocking findings.

**Limits:**

- Interactive only. It never posts without your approval of the exact text.
- It needs a clean working tree. It never stashes or discards your work.
- It never pushes to, merges, closes, retitles or relabels the PR, and never resolves or replies to anyone else's review thread.
- It reports problems in code the PR didn't touch only when the PR makes them reachable or worse.
- It doesn't report style or formatting that a linter would catch.
- It stops if the URL is for a PR in another repo, or if the PR's head moves before posting.
- On your own PR, it can only post comments, because GitHub doesn't let you approve or block your own PR.
- Claude never runs this skill on its own. You must type `/pixie:vet`.

**Output:** a draft review, sorted into Blocking, Should fix, Question and Nit (three at most), with a suggested verdict and a Coverage line saying what it did and didn't check. Its run files, including `review.md`, go to `ai/vet/pr-<number>-<date>-<time>/`. It adds `ai/` to `.git/info/exclude`.

**Follow-up:** you choose to post with the suggested verdict, post as a comment only, edit the draft first, or not post. Posting sends everything as one review, with inline comments on the lines the PR changed. When it finishes, it returns you to the branch or commit you started on. See [Review someone else's pull request](../how-to/review-a-pr.md).

## voice

Finds the copy on a web page that reads as generated, templated or hollow, and rewrites it so it sounds like a person who knows the business wrote it. On pages whose job is to sell, it also makes the copy sell better line by line. Positioning, page structure and the StoryBrand story stay with `pitch`.

It aims at what readers notice, not at what AI detectors score. Readers who use AI tools every day spot generated copy by its vocabulary, its structure, its lack of originality, its quotes and its tidy endings, and they keep spotting it after the vocabulary is cleaned up. Readers also trust copy less when they suspect a machine wrote it, most of all emotional copy such as about pages. The fix that holds up is specific, first-hand, true detail, so the skill never invents any. It never says a page *was* written by AI, never runs a detector, and never promises a conversion lift: no study shows that removing tells raises conversion. The sources are in `skills/voice/references/research/`.

**Argument:** a route or URL (`/`, `/about`), `site` for the whole site, or `resume` to carry on a site run that stopped. It works only on pages whose source is in the current repo.

**How it works:**

1. Reads `docs/agents/voice.md`, the voice profile. If it's missing, it drafts one from the brand's best human writing in the repo (blog posts with a byline, founder notes, the README), and asks you to confirm it, each page's job (`sell`, `explain`, `legal` or `support`) when your request doesn't make it clear, and house style that looks like a tell, such as dashes. If `docs/agents/pitch.md` exists, it uses its customer words and verified facts.
2. Captures the page's visible text, title, meta description and first screen, and a script scans it for tells:
   - marker words ("seamless", "elevate", "a testament to");
   - reflexive constructions ("not just X, it's Y" and its masked forms, trailing ", ensuring…" clauses, "serves as");
   - stock marketing formulas ("Unlock the power of", "Ready to get started?");
   - signposting, vague attribution and chatbot residue;
   - matching card grids, emoji lists, stacked fragments;
   - flat sentence rhythm and dash density.

   The tell list is a dated data file, because tells change with each model generation.
3. A `voice-reader` subagent, which sees only the text, the first-screen shots, the scan and the voice file, reads the page first and gives its impression (`human`, `mixed` or `generated`). It then confirms or dismisses each scan hit in its place and rates 25 checks across five lenses: generated patterns, sameness, specific and true, sounds like them, and line-level selling. A script turns the ratings into a 0–10 score per lens. A finding must quote the page exactly, or it's thrown away.
4. Maps each finding to the file and line its words live in.
5. Writes 3–5 rewrite variants for each weak passage, each from a different angle (plain, specific, customer words, first-hand, opinion, cut, voice). A script drops any variant that has a tell, loses a number or a fact the passage must keep, adds a number not in the page or the voice file, rewords a quotation, or reads above grade 9. A `voice-judge` subagent scores the rest, plus the current copy, blind. It also watches for de-AI traps, such as a dash swapped for a semicolon or "Real X. Not Y.". Deleting the passage can run as one of the candidates, so a cut competes with rewrites. Fixes with one right text, such as deleting "I hope this helps!" or replacing a claim that contradicts a verified fact, are direct fixes and skip the contest.
6. Writes the report, then asks once whether to fix, file or leave the findings.

For a whole site, it scans every page, then gives the full read and contest to key pages (home, product, pricing, about, landing pages, and any page with clusters of tells, at most 10). A script finds phrases shared across pages and tells repeated on several pages, which usually come from one component, so one fix covers them all. Progress is saved, so `/pixie:voice resume` picks up where it stopped.

**Limits:**

- It judges the page visitors get. With no way to capture it (no Playwright and no browser MCP), it stops.
- Rewrites use only facts from the page or the voice file. Anything else becomes a `[NEEDS: …]` placeholder and a question for you. It never rewrites testimonials or quoted speech.
- The scan's thresholds come from studies that didn't measure marketing pages, so they're leads for the reader to weigh, not verdicts.
- For health, safety, sustainability, financial or investor claims, the report says a qualified person must review the final text after the last AI edit.
- Claude never runs this skill on its own. You must type `/pixie:voice`.

**Output:** `ai/voice/<date>-<slug>/report.md`, with the shots and the run's JSON beside it. If git doesn't already ignore `ai/`, it adds that line to `.gitignore`. The report has:
- the reader's first impression and its top cues;
- the five lens scores and what the scan measured;
- the findings ranked S1 to S4, each with its source file and line;
- the direct fixes and the winning rewrites, with every candidate's scores;
- the owner questions: the real material only you can supply.

A site run writes `ai/voice/<date>-site/report.md`, linking each key page's report.

**Follow-up:**
- **Fix** applies the winning rewrites and direct fixes, leaving `[NEEDS: …]` placeholders visible. Then it runs your checks and re-captures the page, a fresh reader reads it again, and the report gets a before-and-after table that lists any check that got worse. It doesn't commit.
- **File** opens one issue per finding you pick.
- **Leave** keeps the report.

## walk

Watches a first-time user try to get one real thing done in the running app, such as "send a beta reader a formatted copy of the book", and finds where they lose their way: finding things, understanding them, knowing whether an action worked, and recovering from a wrong turn. It covers a task that crosses several screens. `poke` covers one section's code, `design-critique` one screen's looks, and `break` hostile input.

**Argument:** a goal file, or a goal in your own words, plus an optional persona. `all` walks every saved goal, one after another.

**How it works:**

1. Checks the project's verification skill against what a walk needs from it, such as a role-and-name outline of the screen, the live menu bar, and actions that fail loudly. It reads the skill's docs first, then runs a few quick probes once the app is up. It says what's missing and carries on, marking findings a missing item could have caused as low-confidence.
2. Agrees the goal and persona with you before anything launches. Goals are files saved next to the verification skill's feature map, so later runs can repeat them. If there are none yet, it offers to write three from the feature map.
3. Copies only the goal, the persona and a short guide to the harness commands into a sealed run folder. A hidden Setup step in the goal file prepares the app's test data, and the walker never sees it.
4. A `journey-walker` subagent tries the goal as the persona would, seeing only that folder and the screen. It writes a think-aloud log of each step. When stuck, it asks for a hint, and Claude answers with one entry from the feature map. A hint it needed counts as a finding, and a request no entry answers is a gap in the map.
5. A script checks the walker's tool calls for reads outside its folder and files left in the repo, lists its harness commands, and counts the images it viewed.
6. A `journey-triager` subagent, which can read the code, checks every finding against the code and the app. It labels each one `real`, `harness artifact`, `walker error`, or `split` into real and not-real halves, and corrects the severity.
7. Restarts the app from its Baseline before the next goal.

**Limits:**

- It needs a verification skill. Without one, it stops and recommends `create-verifier`.
- It drives one app instance and walks goals one at a time. Each goal often takes 10–20 minutes.
- The walker stops before steps the harness can't do, such as a native Save dialog. The goal file says where.
- Claude never runs this skill on its own. You must type `/pixie:walk`.

**Output:** a report at `ai/walk/<date>/report.md`, with each goal's run folder, triage and audit beside it. If git doesn't already ignore `ai/`, it adds that line to `.gitignore`. The report has each goal's outcome and costs (actions, backtracks, hints, images viewed, dead ends, tokens, tool calls, time), then the real findings ranked S1 to S4, each with a suggested action. Hints, gaps in the feature map, and gaps in the verification skill have their own sections, apart from the findings.

**Follow-up:** in one prompt, it asks whether to fix, file or leave the findings, whether to label filed issues `ready-for-agent` (the default is no), and what to do with the gaps in the verification skill: run `maintain-verifier`, file them as one issue, or leave them. Run `tackle` on the issues to fix them.

