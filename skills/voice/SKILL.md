---
name: voice
description: Make a web page, or a whole site, that you're building read as if a person who knows the business wrote it. Captures the page's text, scans it for AI-writing tells (marker words, reflexive contrasts, trailing -ing clauses, stock marketing formulas, matching card grids, flat rhythm), has a code-blind reader confirm or dismiss each one and score five lenses 0–10, then writes line-level rewrites chosen by a blind judge from 3–5 variants each. Never invents facts: missing proof becomes a placeholder and a question for the owner. Saves a report under ai/voice/, then asks whether to fix, file or leave the findings.
disable-model-invocation: true
---

# Voice

Find the copy on a page that reads as generated, templated or hollow, and rewrite it so it reads like a person who knows the business wrote it. Where the page's job is to sell, also make it sell better line by line.

The aim is what a reader notices, not what a detector scores. Readers keep spotting generated copy after its vocabulary is scrubbed. The fix that holds up is specific, first-hand, true detail, so this skill never invents any. [references/rubric.md](references/rubric.md) is the rubric the reader and the judge use, and [references/research/](references/research/) has the sources.

Four rules run through every step:
- **Never pad.** A page that already reads as a person wrote it is a valid result, and the report says so. Never add, stretch, or upgrade a finding to fill a slot or a severity.
- **Never claim authorship.** Say "reads as generated" and name the tell. Nothing here proves who wrote a page.
- **Never promise a lift.** No study shows that removing tells raises conversion. Say which lens a change improves and why.
- **Never run or quote an AI detector.** A detector answers "was a model involved?", not "would a person trust this?".

Voice works sentence by sentence. Positioning, page structure, StoryBrand and CTA strategy belong to `pitch`, visual design to `design-critique`, and help pages to `scribe`. A finding that is only about one of those goes in the report's **Out of scope** list with a pointer.

`SCRIPTS` is `${CLAUDE_SKILL_DIR}/scripts` and `CAPTURE` is `${CLAUDE_SKILL_DIR}/../pitch/scripts/capture.mjs`. `voice.py` needs Python 3 and imports `pitch.py` from beside `CAPTURE`. Capture needs Node and the Pixie Playwright cache.

**Keep the user's reading short.** Terminal replies are about 200 words. Ask a few questions at a time, each with a recommended answer. The detail goes in the report.

## 0. What to work on

Voice works on pages whose source is in the current repo, so it can map each finding to a file and fix it.

- `/pixie:voice ROUTE-or-URL`: one page. A route resolves against the local app's URL (step 2).
- `/pixie:voice site [BASE_URL]`: the whole site (step 9).
- `/pixie:voice resume`: carry on the newest unfinished site run under `ai/voice/`.

If the page's copy isn't in this repo at all (someone else's site), say that voice only works on repo sites, and stop.

Make the run folder `RUN` = `ai/voice/YYYY-MM-DD-SLUG/`, where `SLUG` comes from the route (`home` for `/`). Add `-2` if it exists. Check `git check-ignore -q ai/voice`. Only if that fails, add an `ai/` line to `.gitignore`.

## 1. Voice file

Read `docs/agents/voice.md`. If it's missing, draft it before asking anything: [references/voice-file.md](references/voice-file.md) has its format and how to infer a voice from the brand's best human writing. If `docs/agents/pitch.md` exists, use its facts and customer words rather than asking again. Then ask the user to confirm or correct, in one AskUserQuestion with up to 4 questions, each with your recommended answer:
- whether the drafted voice profile is right (show the traits and one reference passage);
- each page's job (`sell`, `explain`, `legal` or `support`), only when the user's request and the page don't make it clear;
- house style that looks like a tell: dashes, Title Case headings, deliberate "not X, but Y" positioning;
- where customer words and verified facts live, if neither file has them.

"Don't know" is a fine answer. The checks that need it are rated `na`, never guessed. Save the file.

For each page, write `RUN/context.md`: the whole voice file; then, if `docs/agents/pitch.md` exists, its **Audience**, **Customer words** and **Verified facts** sections, under a line that says they come from it; then one line naming the page's row, such as `This page: About (/about), job: sell`. For a page with no row, add one to the voice file first.

House style beats the tell list. `ALLOW` lists what the profile permits: `em-dash` when dashes are house style, `title-case` for Title Case headings, `contrast` when "not X, but Y" is deliberate positioning (still one per section at most), `triads` when they're a deliberate device.

Rewrites may use only the facts on the page or in the context. Anything else becomes a `[NEEDS: …]` placeholder.

## 2. Capture and scan

- **Tools.** Capture runs from Pixie's own cache, `~/.cache/pixie/playwright`. `/pixie:design-setup` owns it: its **Install Playwright** offer (step 7, offer 2, in `${CLAUDE_SKILL_DIR}/../design-setup/SKILL.md`) says when the cache is ready and gives the install commands. If Node works but the cache isn't ready, make that offer now, and install only on yes.
  - **No Node, or the user says no:** use a connected browser MCP. Save `RUN/shots/fold-390.png` and `fold-1280.png`, and write `RUN/page.json` by hand in capture.mjs's shape, with every visible text block, its tag, heading level, section and position.
  - **No browser at all:** stop. Judge the page that visitors get, not the templates: components, CMS content and conditionals change what's shown.
- **The app.** Follow step 3 of `${CLAUDE_SKILL_DIR}/../design-critique/SKILL.md`: the verification skill, or else ask for the launch command and confirm it. Track every process you start. A deployed preview or staging URL works too.
- **Capture and scan.**

  ```bash
  node CAPTURE --url "URL" --out "RUN" --light [--storage-state FILE]
  python3 SCRIPTS/voice.py scan --run "RUN" --allow "ALLOW"
  ```

  `--light` takes the first screen at 390 and 1280 wide plus all the page's visible text (`page.json`). `scan.json` holds:
  - `hits`: every tell found, with its check ID, label, the matched words and the block it's in;
  - `metrics`: sentence and paragraph rhythm, dashes and exclamation marks per 1,000 words, word length, the commonest sentence opener, reading grade;
  - `flags`: the measures past their limits, each with the number and the limit;
  - `clusters`: sections with three or more different tells;
  - `repeated_phrases`: five-word runs that appear in two or more blocks.

  The scan reads the page title, the meta description and everything outside the nav and footer. Exit 3 from capture means the cache isn't ready. Exit 1 means the page didn't load, often because the server wasn't up yet: check the URL answers, then retry once.

## 3. Read

```bash
python3 SCRIPTS/voice.py brief --run "RUN" --rubric "${CLAUDE_SKILL_DIR}/references/rubric.md" --context "RUN/context.md"
```

It writes the reader's sealed folder, `RUN/reader/`: `page.md` (the text in reading order, first screen marked), `scan.json`, the first-screen shots, `manifest.json`, `rubric.md` and `context.md`. Nothing else goes in it.

Start one `pixie:voice-reader` agent with the absolute path of `RUN/reader` and nothing else: no code, and no view of your own. Save its reply to `RUN/reader-reply.json`. Then:

```bash
python3 SCRIPTS/voice.py review --run "RUN" --reply RUN/reader-reply.json --rubric "${CLAUDE_SKILL_DIR}/references/rubric.md"
```

`RUN/review.json` gets:
- the lens scores;
- the reader's first impression (`human`, `mixed` or `generated`, with its top cues);
- the scan hits it dismissed and why;
- `accepted` findings, numbered F1… by severity;
- `rejected` findings with the reason, such as a quote that isn't on the page.

Exit 1 with `problems` means the ratings are incomplete. Send those lines back to the same reader once, then review again. If they're still wrong, report the lenses as unscored.

## 4. Map findings to the source

For each accepted finding, find where its words live: templates, components, content or Markdown files, translation files. Record `file:line`. Copy from a CMS or database isn't in the repo: mark it **content source: CMS**, and a fix then gives paste-ready text.

If the same words show up on many pages, they usually come from one component. Say so: one fix there covers them all.

## 5. Rewrites: variants, a blind judge, a winner

[references/rewriting.md](references/rewriting.md) is how to write variants, what they must keep, and the traps to avoid. Read it before writing any.

1. **Sort out the direct fixes first.** Fixes with one right text skip the contest. The reference lists them. Lint each one's new text with `voice.py lint --placeholders-ok`. List them as **Direct fixes** in the report.
2. **Choose the slots.** Each remaining accepted finding with a `slot` and severity S1–S3 is a slot, up to 8, most severe first. One slot can answer several findings. Name it `FN.KIND`, such as `F2.body`, after its first finding. Never make a slot of quoted speech or a testimonial. Findings left over past 8 go in the report's **Not rewritten** list, and the terminal summary offers another round on them.
3. **Write 3–5 variants per slot**, each from a different angle in the reference. When the passage might be better gone, one variant is a cut with `"text": ""`, so deleting it competes with rewriting it. In a site run, a fact found only on another page isn't verified. The slots are read together on one page, so don't lean on the same phrase in every slot, and don't retell a fact or story another section already tells: a reader notices the second telling. Write them to `RUN/variants.json`:

   ```json
   [{"slot": "F2.body", "finding": "F2", "must_fix": "The intro is a scene-setting run-up with three marker words and says nothing a reader can check.",
     "current": "In today's fast-paced world, …", "keep": ["14-day trial"],
     "variants": [{"angle": "specific", "text": "…"}, {"angle": "cut", "text": "…"}, {"angle": "voice", "text": "…"}]}]
   ```

   `must_fix` is the problem in one sentence the judge can check a candidate against. `current` is the passage now, exactly as `page.md` has it. It always runs as the control, so a rewrite has to beat it. `keep` lists the facts in it that must survive: the finding's `keep`, plus any price, guarantee or limit.
4. **Gate and seal.**

   ```bash
   python3 SCRIPTS/voice.py variants --run "RUN" --file RUN/variants.json --allow "ALLOW" [--sell]
   ```

   Pass `--sell` when the page's job is `sell`. A variant is dropped if it has a tell (placeholders are fine), more than one dash, too many words, a number found in neither the page nor the context, loses a number or a `keep` item from the current text, rewords a quotation, or reads above grade 9. Exit 2 means a slot has fewer than 2 new variants left: write replacements and run it again. Then it writes `RUN/judge/` with the candidates shuffled and labelled A, B, C…, with no angles and nothing marking which is current. The key stays outside.
5. **Judge.** Start one `pixie:voice-judge` agent with the absolute path of `RUN/judge` and nothing else. You wrote the variants, so you don't judge them. Save its reply to `RUN/judge-reply.json`.
6. **Tally.**

   ```bash
   python3 SCRIPTS/voice.py tally --run "RUN" --scores RUN/judge-reply.json
   ```

   Candidates rank by how many of the slot's lenses they're first on, then by total, then by length. The winner is the best-ranked one the judge says fixes the finding and that repeats no five-word phrase from an earlier slot's winner. `passed_over` says which higher-ranked candidates lost and why: show them. If no candidate fixes the finding, say so and don't present the winner as a fix. If the current copy wins, the report says to keep it. Exit 1 means the judge's reply is incomplete: send the problems back once.

   An empty cut is the shortest candidate, so it wins any tie on wins and total. That's deliberate: when deleting is as good as rewriting, less copy is better. Name the tied rewrite in the report as the alternative.

   The tally only catches repeated five-word runs. Read the winners in place on `page.md` too: if two of them, or a winner and an untouched section, make the same point or tell the same story, keep it where it does the most work. If the repeat is one image or phrase in an otherwise strong winner, drop that phrase from it, lint it again and say so. Pass the winner over for the next-ranked candidate only when the repeat is its main point. Either way, note it under that slot in the report.

## 6. Report

Write `RUN/report.md`:

```markdown
# Voice: PAGE

- **URL:** URL · **Date:** YYYY-MM-DD, commit SHORT_SHA · **Voice file:** docs/agents/voice.md (updated DATE) · **Tell list:** dated TELLS_UPDATED
- **First impression:** reads as generated / mixed / human. The reader's top cues: "…", "…".

## Scores

| Lens | Score | Weakest checks |
|---|---|---|
| Generated patterns | 3 | tells.formula, tells.constructions |
(all five; "not scored" with the reason when every check was na)

## What the scan measured

One short table of the flags (each measure, the page's value, the limit), the clusters by section, and the scan hits the reader dismissed with its reasons.

## Findings

### F1 [S1] `tells.residue`: "I hope this helps!" is live in the pricing FAQ
- **Where:** section 4 · `resources/views/pricing.blade.php:88`
- **Observed:** …
- **Fix:** …
- **Rewrite:** see R1 (or: direct fix)

## Rewrites

### Direct fixes
- F1 `pricing.blade.php:88`: delete "I hope this helps!".

### R1 `F2.body` (answers F2, F5)
**Winner** (angle: specific; first on 3 of 4 lenses; fixes F2): "…"
| Candidate | human | specific | voice | sell | Wins | Fixes |
(every candidate, the current copy marked, with the judge's one-line note; passed-over candidates and why; dropped variants and why)

### Not rewritten
Findings past the 8-slot cap, by ID, with an offer of another round.

## Owner questions

Every [NEEDS: …] placeholder as a question, most useful first, with where it goes. Also any customer words a rewrite puts in quote marks: publishing them as a testimonial needs the customer's permission. With no placeholders, list at most three things the owner could supply or confirm that would most improve the page (customer words, a real testimonial, a fact a winner leans on), or "None."

## Out of scope · Not checked

Hand-offs to other skills; rejected findings and why; checks rated na and why; claims that need a qualified reviewer.
```

Keep every heading. A section with nothing in it says "None." and why in a few words ("None: the reader found one passage, and cutting it won."), so the reader can tell an empty section from a skipped step.

In the terminal: the first impression, the five scores on one line, up to three findings to fix first (or "nothing urgent"), how many rewrites changed the copy, how many owner questions there are, and the report's path.

## 7. Ask once: fix, file or leave

Ask once, with AskUserQuestion. If the user's request already says which one ("report only", "go ahead and fix it"), don't ask: do that, and say so in the reply. "Report only" or "don't change anything" means the site's files. The run's own files are still written: the report, the voice file (the user is told it was drafted and can delete it), and the `ai/` line in `.gitignore`. List them in the reply.

- **Fix.** Apply every winning rewrite and direct fix in the source files. A winning cut removes the element, not just its text. Leave each `[NEEDS: …]` placeholder visible and list it for the user, because only the owner can fill it. Copy from a CMS goes in a paste-ready block in the report. Then check the result:
  1. Run the repo's checks that cover the changed files: lint, related tests, the build.
  2. Capture again into `RUN/after/`, then run `scan` and `brief` there, and have a **new** `voice-reader` (never the first one) read it, then `review`.
  3. Run `python3 SCRIPTS/voice.py compare --before RUN/review.json --after RUN/after/review.json`.

  Add a **Before and after** section: score deltas, the first impression, tell counts, and every check that got worse. A regression is reported, never hidden. Offer one more round on the regressions only. **Don't commit.** Show the changed files.
- **File as issues:** one GitHub issue per finding the user picks, holding its report entry and the winning rewrite. Ask whether to label them `ready-for-agent`. If `docs/agents/pixie-labels.md` exists, use its label for that role.
- **Leave it:** the report is saved, and nothing else changes.

## 8. Clean up

Whatever the user picked, and also when the run stops early:
- Stop the processes this run started, or run the verification skill's Cleanup.
- Delete `RUN/reader/` and `RUN/judge/`.
- Keep the report, the shots, the JSON and `context.md`: they're the evidence, and the baseline for the next run.

## 9. Whole site

Large sites run in phases with saved state, so a run can stop and resume. `SITE` = `ai/voice/YYYY-MM-DD-site/`.

1. **Find the pages:** `BASE/sitemap.xml`, else the repo's routes, static pages or content folder, else the homepage's nav and footer links. Same-origin pages only. Leave out assets, feeds and paginated archives.
2. **Scan every page.** It's cheap: capture each with `--light` into `SITE/pages/SLUG/`, then `scan`. Write `SITE/state.json`:

   ```json
   {"base": "BASE", "pages": [{"slug": "home", "url": "…", "tier": "key", "status": "scanned"}]}
   ```
3. **Sort them.**
   - **Key** pages get the full read and contest: home, product, pricing, about, landing pages, plus any page whose scan has clusters or residue. At most 10.
   - The rest get **scan only**: their residue and direct fixes, nothing else.

   Show a table of slug, tier, job, word count and the scan's tell count, and get one confirmation.
4. **The site view.**

   ```bash
   python3 SCRIPTS/voice.py site --run "SITE"
   ```

   `site.json` lists each page's counts, the six-word phrases shared by 3 or more pages (boilerplate, usually one component), and identical tells on 2 or more pages. Fix those once, at their source.
5. **Each key page.** Run steps 1–5 with `RUN` = `SITE/pages/SLUG/`. Run up to 4 readers at once, then up to 4 judges at once. Each agent's reply goes to a file. You read only the `review` and `tally` output. Set each page's `status` (`scanned`, `read`, `done`) as it goes, so `resume` picks up where the run stopped.
6. **Report.** `SITE/report.md` has:
   - a table of each key page's first impression and five scores;
   - the shared boilerplate and repeated tells, with their source files;
   - the scan-only pages' residue and direct fixes;
   - the owner questions across the site, without repeats;
   - a link to each key page's own `report.md`.

   The terminal gets the same 200-word summary.
7. **Ask once** as in step 7. Fix works on the shared components first, then page by page, re-reading each changed key page.
