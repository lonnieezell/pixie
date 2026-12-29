---
name: pitch
description: Audit a marketing page, or a whole marketing site, that you're building, against StoryBrand (SB7) merged with positioning, proof, copy, conversion and audience-fit methods. Captures what a visitor sees, has a code-blind critic score seven lenses 0–10 with a pass/fail grunt test, infers the page's BrandScript and positioning, maps findings to source files, and writes rewrites chosen by a blind judge from 3–5 variants each. Saves a report under ai/pitch/, then asks whether to fix (a full rework that is re-scored afterwards), file or leave the findings.
disable-model-invocation: true
---

# Pitch

Find out whether a marketing page makes its case to the visitor it's meant for, and make it better. StoryBrand's SB7 is the backbone, and other methods fill its known gaps: positioning, proof, line-level copy, focus and audience fit.

[references/lenses.md](references/lenses.md) is the rubric the critic and the judge read. [references/methods.md](references/methods.md) says where each check comes from and how strong its evidence is: read it only when the user asks why a check exists. No method has controlled evidence that it raises conversion, so never tell the user a change *will* lift conversion. Say which lens it improves and why.

A page that already makes its case is a valid result, and the report says so. Never add, stretch, or upgrade a finding to fill a slot or a severity.

Pitch covers messaging and conversion on marketing pages. Visual design goes to `design-critique`, user docs to `scribe`, and app task flows to `walk`. A finding that is only about one of those goes in the report's **Out of scope** list with a pointer.

`SCRIPTS` below is `${CLAUDE_SKILL_DIR}/scripts`. `capture.mjs` needs Node and the Pixie Playwright cache, and `pitch.py` needs Python 3.

**Keep the user's reading short.** Terminal replies are about 200 words. Ask a few questions at a time, each with a recommended answer. The detail goes in the report.

## 0. What to audit

- `/pixie:pitch ROUTE-or-URL`: one page. A route resolves against the local app's URL (step 2).
- `/pixie:pitch site [BASE_URL]`: the whole site, tiered (step 9).
- `/pixie:pitch resume`: carry on the newest unfinished site run under `ai/pitch/`.

Make the run folder `RUN` = `ai/pitch/YYYY-MM-DD-SLUG/`, where `SLUG` comes from the route (`home` for `/`). Add `-2` if it exists. Check `git check-ignore -q ai/pitch`. Only if that fails, add an `ai/` line to `.gitignore`.

## 1. Context

Read `docs/agents/pitch.md`. If it's missing, draft it in the format in [references/context-file.md](references/context-file.md), from what the repo and the site already say: the README, the current copy, pricing, testimonials. Then ask the user to confirm or correct the parts the page can't say about itself, in one AskUserQuestion with up to 4 questions, each with your recommended answer:
- who it's for, and B2C, B2B with one buyer, or B2B with a buying group;
- the page's goal, its traffic source and the visitors' awareness level;
- competitors and alternatives;
- whether customer words exist (reviews, interviews, support tickets) and where.

"Don't know" is a fine answer: the checks that need it are then rated `na`, never guessed. Save the file.

For each page, copy the whole file to `RUN/context.md` and add one last line that names the page's row in its **Pages** table: `This page: Home (/)`. For a page with no row, add a row first: ask the user for its goal, and leave traffic and awareness empty if they don't know.

Verified facts matter most. Rewrites may use only the facts in the page or the context file. Anything else becomes a `[placeholder]`.

## 2. Capture

- **Tools.** Capture runs from Pixie's own cache, `~/.cache/pixie/playwright`. `/pixie:design-setup` owns it: its **Install Playwright** offer (step 7, offer 2, in `${CLAUDE_SKILL_DIR}/../design-setup/SKILL.md`) says when the cache is ready and gives the pinned install commands. If Node works but the cache isn't ready, make that offer now, and install only on yes.
  - **No Node, or the user says no:** use a connected browser MCP that can resize the viewport. Save `RUN/shots/fold-390.png` and `fold-1280.png`, plus full-page segments, and write `RUN/page.json` by hand in capture.mjs's shape, with at least the blocks and actions.
  - **No browser at all:** stop. Never judge a page from its source code: the critic must see what visitors see.
- **The app.** A local dev server is usually needed. Follow step 3 of `${CLAUDE_SKILL_DIR}/../design-critique/SKILL.md`: the verification skill, or else ask for the launch command and confirm it. Track every process you start. A deployed preview or staging URL works too.
- **Capture and checks.**

  ```bash
  node SCRIPTS/capture.mjs --url "URL" --out "RUN" [--storage-state FILE]
  python3 SCRIPTS/pitch.py checks --run "RUN"
  ```

  This writes:
  - the first screen at 390 and 1280 wide (`shots/fold-WIDTH.png`);
  - the full page at 1280 in segments of 1600px, up to 8 of them (`shots/page-1280-N.png`);
  - `page.json`: every visible text block, action, image and form field, with its position, its section and whether it's in the first screen at each width;
  - `checks.json`: reading grade, filler words, CTA labels and where they repeat, first-screen counts, form fields, and `dead_links`, the same-site buttons and links whose target answers 404 or doesn't answer.

  Pages taller than 12,800px are cut off, and `truncated` in `checks.json` says so. Exit 3 means the cache isn't ready. Exit 1 means the page didn't load: check the URL and that the app is up.

## 3. Critique

```bash
python3 SCRIPTS/pitch.py brief --run "RUN" --lenses "${CLAUDE_SKILL_DIR}/references/lenses.md" --context "RUN/context.md"
```

It writes the critic's sealed folder, `RUN/critic/`: the screenshots, `manifest.json`, `page.md` (the page's text in reading order with the first screen marked), `checks.json`, `lenses.md` and `context.md`. Nothing else goes in it. Don't view the screenshots yourself: the critic does.

Start one `pixie:pitch-critic` agent. Give it the absolute path of `RUN/critic` and nothing else: no code, no summary of what you think is wrong. Save its reply to `RUN/critic-reply.json`. Then:

```bash
python3 SCRIPTS/pitch.py review --run "RUN" --reply RUN/critic-reply.json --lenses "${CLAUDE_SKILL_DIR}/references/lenses.md"
```

It writes `RUN/review.json`:
- the lens scores, worked out from the critic's ratings;
- the grunt test result;
- the BrandScript and positioning the page implies;
- `accepted` findings, numbered F1… by severity;
- `rejected` findings, each with the reason (for example, a quote that isn't on the page).

Exit 1 with `problems` means the ratings are incomplete or invalid. Send those lines back to the same critic once and review again. If they're still wrong, report the lenses as unscored.

## 4. Map findings to the source

For each accepted finding, find where its words and section live in the repo. Search for the quoted text (templates, components, content or Markdown files, translation files) and record `file:line`. Copy that comes from a CMS or database isn't in the repo: mark it **content source: CMS**. A fix then gives the new copy for the user to paste, not a code edit.

The critic doesn't follow links, so `dead_links` in `checks.json` is yours to report. Each dead target behind a CTA is an S1 finding (`focus.one-action`: a CTA that goes nowhere). On a local dev server, first check whether the route exists in the repo. If it does, the target is fine in production: move it to **Not checked** with that reason.

## 5. Rewrites: variants, a blind judge, a winner

The winning rewrite for each slot comes from a contest, not from your first draft.

1. **Sort out the direct fixes first.** Some fixes have only one right text, and a contest adds nothing to them:
   - using one CTA label everywhere, when the site already uses that label;
   - putting a verified fact where it's missing, such as "14 days free. No card needed.";
   - correcting a number to the verified one.

   List these as **Direct fixes** in the report, each with its exact text. They don't take a slot.
2. **Choose the slots.** Take `hero.headline`, plus each remaining accepted finding with a `slot` and severity S1–S3, up to 6 slots in total, most severe first. One slot can answer several findings. List them in that order in `variants.json`. Earlier slots get first claim on a phrase (step 6).
3. **Write 3–5 variants per slot**, each from a different angle, so the judge gets real alternatives and not five wordings of one idea. Choose the angles that fit the slot and the awareness level:

   | Angle | Leads with |
   |---|---|
   | `offer` | what it is and how to get it, plainly (most aware visitors) |
   | `outcome` | the success, and who they become |
   | `problem` | the external problem and how it feels |
   | `difference` | what the alternatives can't do |
   | `shift` | the change that makes this matter now |
   | `customer` | the customers' own words (only when the context lists some) |
   | `proof` | the strongest verified fact or result (product aware visitors) |

   - Rules for every variant:
     - keep to the context file's voice;
     - use only the page's facts and the context file's verified facts, with a `[placeholder]` for anything else. In a site run, a fact found only on another page of the site isn't verified: sites contradict themselves, which is what the site lens checks;
     - a slot ending in `headline`, `subhead` or `cta` has a limit of 12, 30 or 5 words;
     - don't lean on the same quote or phrase in every slot. The slots will be read together on one page.
   - Section slots get the section's full copy: heading, body, and the steps or bullets, one per line.
   - Each slot's `lenses` come from the first row it fits:

     | Slot | Lenses |
     |---|---|
     | `*.cta` | first, focus, copy |
     | `hero.*` | first, story, position, copy, fit |
     | `section.stakes`, `section.success`, `section.plan`, `section.guide` | story, proof, copy |
     | `section.value`, `section.explanatory` | position, proof, copy |
     | `section.transitional`, `section.faq` | focus, proof, copy |
   - Write them to `RUN/variants.json`:

   ```json
   [{"slot": "hero.headline", "finding": "F1", "must_fix": "The headline never says it's bookkeeping software or who it's for.",
     "lenses": ["first", "story", "position", "copy", "fit"],
     "current": "Unlock seamless bookkeeping", "variants": [{"angle": "offer", "text": "…"}, {"angle": "outcome", "text": "…"}, {"angle": "difference", "text": "…"}]}]
   ```

   `must_fix` is the problem the findings name, in one sentence the judge can check a candidate against. `current` is the page's current copy (`null` for a new section). It always runs as the control, so a rewrite has to beat what's there.
4. **Gate and seal.**

   ```bash
   python3 SCRIPTS/pitch.py variants --run "RUN" --file RUN/variants.json --context RUN/context.md
   ```

   This drops each variant that uses a filler word, breaks the word limit, has a number found in neither the page nor the context, or reads above grade 9. It prints what it dropped. If a slot is left with fewer than 2 new variants, write replacements for the dropped ones and run it again. Then it writes `RUN/judge/`: the candidates per slot, shuffled and labelled A, B, C… with no angles and no marking of which one is current, plus `page.md`, `lenses.md` and `context.md`. The key stays outside the folder.
5. **Judge.** Start one `pixie:pitch-judge` agent with the absolute path of `RUN/judge` and nothing else. Save its reply to `RUN/judge-reply.json`. You wrote the variants, so you don't judge them. The judge scores each candidate on the slot's lenses and says whether it solves `must_fix`.
6. **Tally.**

   ```bash
   python3 SCRIPTS/pitch.py tally --run "RUN" --scores RUN/judge-reply.json
   ```

   Candidates are ranked by how many of the slot's lenses they're first on. Ties go to the higher total, then the shorter text. The winner is the best-ranked candidate that the judge says fixes the finding and that repeats no 5-word phrase an earlier slot's winner used.
   - `passed_over` lists the higher-ranked candidates that lost on those rules, and why. Show them in the report.
   - If no candidate fixes the finding, `fixes_finding` is false. Say so in the report. Don't present the winner as a fix.
   - If the current copy wins, the report says to keep it.

   Exit 1 means the judge's reply is incomplete: send the problems back once.

## 6. Report

Write `RUN/report.md`:

```markdown
# Pitch: PAGE

- **URL:** URL · **Date:** YYYY-MM-DD, commit SHORT_SHA · **Context:** docs/agents/pitch.md (updated DATE)
- **Grunt test:** pass / fail. A stranger would say: offers "…", better because "…", get it by "…".

## Scores

| Lens | Score | Weakest checks |
|---|---|---|
| First impression | 4 | first.offer, first.headline |
(all seven; "not scored" when every check was na, with the reason)

## The story this page tells now

The BrandScript as a table: element, what the page says (quoted), section. Gaps are marked **missing**. Then the positioning statement filled in from the page, with each empty slot marked.

## Findings

### F1 [S1] `first.offer`: the first screen never says what Ledgerly is
- **Where:** section 0, [first screen, 390](shots/fold-390.png) · `resources/views/home.blade.php:12`
- **Observed:** …
- **Fix:** …
- **Rewrite:** see R1

## Rewrites

### Direct fixes
- F12 `site/index.html:17, :51`: change "Get started" and "Sign up" to "Start your free trial".

### R1 `hero.headline` (answers F1, F3)
**Winner** (angle: offer; first on 4 of 5 lenses; fixes F1): "…"
| Candidate | first | story | position | copy | fit | Wins | Fixes |
(every candidate, the current copy marked, with the judge's one-line note; passed-over candidates and why; dropped variants and why)

## Structure

Sections to add, move or remove (structure findings), in the page order the awareness level calls for, with what each one must say.

## Out of scope · Not checked

Hand-offs to other skills; rejected findings and why; truncation; checks rated na and why.
```

In the terminal: the grunt result, the seven scores in one line, up to three findings to fix first (or "nothing urgent"), how many rewrites changed the copy, and the report's path.

## 7. Ask once: fix, file or leave

Ask once, with AskUserQuestion:

- **Fix: full rework.** Apply every winning rewrite, and the structure changes, in the source files:
  - **Build missing sections** (stakes, plan, guide and proof, transitional offer, FAQ) and reorder sections with the project's existing components, tokens and patterns. Read `docs/agents/design-system.md` if it exists. Use no raw colours or sizes, and add no new dependency.
  - **Where only the owner can supply something** (a testimonial, a statistic, a logo), leave a visible `[placeholder]` and list it for the user. Never invent it.
  - **Copy from a CMS** goes into a paste-ready block in the report.
  - **Then check the result:**
    1. Run the repo's checks that cover the changed files (lint, related tests, the build).
    2. Capture again into `RUN/after/`, run `checks` and `brief` there, and have a **new** `pitch-critic` (never the first one) review it.
    3. Run `python3 SCRIPTS/pitch.py compare --before RUN/review.json --after RUN/after/review.json`.

    Add a **Before and after** section to the report: the score deltas, the grunt result, and every check that got worse. A regression is reported, never hidden. Offer one more round on the regressions only.
  - **Don't commit.** Show the changed files.
- **File as issues:** one GitHub issue per finding the user picks, holding its report entry and the winning rewrite. Ask whether to label them `ready-for-agent`. If `docs/agents/pixie-labels.md` exists, use its label for that role.
- **Leave it:** the report is saved, and nothing else changes.

## 8. Clean up

Whatever the user picked, and also when the run stops early:
- Stop the processes this run started, or run the verification skill's Cleanup.
- Delete `RUN/critic/` and `RUN/judge/`.
- Keep the report, the screenshots, the JSON and `context.md`: they're the evidence, and the baseline for the next run.

## 9. Whole site

Large sites run in phases with saved state, so a run can stop and resume. `SITE` = `ai/pitch/YYYY-MM-DD-site/`.

1. **Find the pages.** In order of preference:
   - `BASE/sitemap.xml`;
   - the repo's routes, static pages or content folder;
   - the nav and footer links from capturing the homepage.

   Keep same-origin pages only. Leave out assets, feeds and paginated archives.
2. **Sort them.**
   - **Key** pages get the full audit: home, product or service, pricing, about, landing, role or industry, comparison. At most 10. If there are more, ask which.
   - **Light** pages get only a first-screen capture and the consistency check: blog posts, docs, legal and the rest.

   Show the list as a table of slug, URL, tier and goal, and get one confirmation. Write `SITE/state.json`:

   ```json
   {"base": "BASE", "pages": [{"slug": "home", "url": "…", "tier": "key", "status": "todo"}]}
   ```
3. **Context.** Complete step 1 once for the site, with a row for each key page.
4. **Each key page.** Run steps 2–5 with `RUN` = `SITE/pages/SLUG/`. Run up to 4 critics at once, then up to 4 judges at once. Each agent's reply goes to a file, and you read only the `review` and `tally` output. Set each page's `status` (`captured`, `reviewed`, `done`) as it moves, so `resume` picks up where the run stopped.
5. **Each light page:** `capture.mjs --light` into `SITE/pages/SLUG/`, then `checks`.
6. **The site critic.**

   ```bash
   python3 SCRIPTS/pitch.py site-brief --run "SITE" --lenses "${CLAUDE_SKILL_DIR}/references/lenses.md" --context SITE/context.md
   ```

   Start one `pixie:pitch-critic` with `SITE/critic`. It rates the `site.*` checks (one story, one CTA, no contradictions, product scripts that fit the brand script, coverage of buying roles and jobs, routing, self-serve answers) and writes the brand-level BrandScript. Then review its reply:

   ```bash
   python3 SCRIPTS/pitch.py review --site --run "SITE" --reply SITE/critic-reply.json --lenses "${CLAUDE_SKILL_DIR}/references/lenses.md"
   ```
7. **Report.** Write `SITE/report.md`:
   - a table of each key page's seven scores and grunt result;
   - the `site` lens score with its findings (X1…);
   - the brand BrandScript;
   - the top findings across the site;
   - a link to each page's own `report.md`.

   The terminal gets the same 200-word summary.
8. **Ask once** as in step 7. Fix works page by page in the report's order, then re-scores each changed page and runs the site critic again.
