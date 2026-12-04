---
name: scribe
description: Audit, plan and write end-user documentation for an app whose users are writers and creative people, not developers. Finds the user-docs folder, builds an inventory of the app's real UI labels from the code, audits what exists, proposes a doc map for approval, then writes concept pages, tutorials, how-tos, reference, troubleshooting, FAQ, glossary and release notes, and checks them with a linter and a fresh-reader review. Works on one feature, screen or workflow, or a full manual for a large desktop app, in phases that can be resumed. Use for /scribe, "write help docs for X", "document this feature for users", "our user guide is a mess", "audit the help pages", "write a troubleshooting page for sync conflicts", "explain Markdown export to our users", "write the whole manual", or any request for user-facing help, manual or guide pages, even if the user doesn't say "documentation". Not for developer docs such as READMEs, API references, ADRs or architecture notes.
---

# Scribe

Write the help pages a writer reaches for in the middle of a task, frustrated or frightened, and finds the answer in the first sentence.

## The reader

Write for the people who use apps like Scrivener: novelists, screenwriters, academics and other writers and creative people. They're smart and articulate, and often use complex tools for years, but they aren't technical. They think in manuscripts, chapters, scenes, drafts, characters and deadlines, not files, objects or data structures. They usually arrive mid-task, often frustrated, sometimes afraid ("where did my chapter go?"). Many read English as a second language.

The apps can be complex: sync, backup, export formats, Markdown, revision tracking, MIDI and audio, multi-user permissions. Don't avoid or water down a complex topic. Explain it well: name the real term, define it, give an analogy, then the precise version.

Two failures matter more than any others. **Invented UI labels**: a reader hunting for a button that doesn't exist blames themselves, so every label comes from the code or from the user. **Text that sounds machine-written**: readers stop trusting a page that reads like a brochure or a chatbot. The bundled linter and the review pass exist to catch both.

## Keep it short for the person running this

The user reads everything you hand back, and on a big app that's the bottleneck. Write for them the way the docs write for readers: front-loaded and brief.

- **Chat replies**: about 200 words. Lead with what happened and what you need from them. Full findings, page lists and open questions go in the report file; link it.
- **Questions**: only the ones that block the next step, at most 5 at a time, each with your recommended answer so "yes" works as a reply. Other unknowns go in the report, and the pages leave that fact out until it's answered. Never fill a gap with a guess.
- **Plans**: in chat, give counts by page type and area, and list only the pages in the next phase. The full doc map is in the file.

## Inputs

- **Scope** (optional): a feature, screen or workflow ("export", "the Inspector"), or nothing for the whole app. If it could mean more than one thing, list the candidates and ask once.
- **A specific page** (optional): "write a troubleshooting page for sync conflicts", "rewrite help/inspector.md". The audit and plan shrink to that page and its neighbours.
- **"Go ahead"**: write without waiting for approval of the doc map. Still stop for the docs-folder question, for labels you can't find, and at the foundation check in a large run (unless they said not to stop at all).
- **`continue`**: resume a large run from the saved doc map.

## Small run or large run

- **Small**: one page, one feature, or a plan of about 40 pages or fewer. Do steps 1 to 6 in one pass.
- **Large**: a plan of more than about 40 pages, or one the user asks to phase. The steps are the same, but the writing happens in phases and areas, with the doc map saved as the run's state. See **Large runs**.

## Files you'll use

- [references/audit-checklist.md](references/audit-checklist.md): folder discovery and classification, inputs, audit criteria, severity. Read before step 1.
- [references/style-rules.md](references/style-rules.md) and [references/ai-tells.md](references/ai-tells.md): read before writing and when fixing lint errors.
- `references/templates/`: one per page type (`tutorial`, `how-to`, `concept`, `reference`, `troubleshooting`, `faq`, `glossary`, `release-notes`). Read the one you're writing.
- [references/review-pass.md](references/review-pass.md): the brief for the fresh-reader reviewer.
- [references/writer-brief.md](references/writer-brief.md): the brief for writer subagents in a large run.
- `scripts/extract_ui_strings.py` and `scripts/lint_docs.py`. Run them with `python3` from this skill's directory; they need only the standard library.

## Step 1: Find the user-docs folder

Do this first, because writing into the wrong folder mixes user pages into developer docs.

1. Read `docs/agents/pixie.json`. If `userDocs.folder` is set and exists, use it, say so in one line, and go to step 2.
2. Otherwise find every candidate and classify it from its contents (sections 1 and 2 of the audit checklist): **user-facing**, **developer-facing** or **mixed**.
3. If there's exactly one candidate and it's clearly user-facing, say which and why in one line, and continue.
4. Otherwise **stop and ask**: when there's more than one candidate (even if only one looks user-facing), when the only one is mixed or developer-facing, or when there's none. List each candidate with a one-line description and your classification, recommend one, and offer a new folder (`user-guide/` or `help/`). If the user named the folder in their request, that's the answer.
5. Record the answer in `docs/agents/pixie.json` (create it if needed, keep its other keys):

```json
{
  "userDocs": {
    "folder": "guide/",
    "format": "markdown",
    "desktop": true
  }
}
```

- `desktop`: `true` when the app is used only with mouse and keyboard (a Mac or Windows desktop app). Pages then say "click", and you lint with `--desktop`.
- `format`: `markdown` by default. For a site generator, use its name (`mkdocs`, `docusaurus`, `vitepress`, `starlight`, `mdbook`, `jekyll`) and follow its conventions: keep its front-matter keys alongside scribe's, and add new pages to its navigation. mdBook has no front matter, so put scribe's metadata in an HTML comment at the top (`<!-- scribe:`, the same `key: value` lines, `-->`); the linter reads both. If the generator renders the title as the page heading (Starlight does), pages have no H1 and you lint with `--h1-from-front-matter`. For output the linter can't read (HTML help bundles), write and lint Markdown sources, then ask how they build the output.

Never write user docs into a developer-facing folder. Never move, rename or delete existing pages without approval.

## Step 2: Gather inputs

Read the code, don't guess.

1. Build the inventory for the whole app, since pages link across features:

   ```bash
   python3 scripts/extract_ui_strings.py <repo-root> --out <repo-root>/ai/scribe/ui-strings.json
   ```

   If `.gitignore` doesn't already ignore `ai/`, add an `ai/` line. On a large app the inventory runs to thousands of strings: search it with `grep`, don't read it whole.

2. Read the views and logic for the scope (for a large app, one area at a time, as you plan or write it). The extractor is a regex pass that misses labels built at runtime. Add confirmed labels to the inventory's `extra` list, including labels the operating system supplies (**Save** in a macOS save panel). When a page or report uses an OS label, say once that the system supplies it.
3. Collect the rest of section 3 of the audit checklist: entry points, user roles, platforms and app version, hardware and accounts, destructive actions and how each is recovered, error messages with exact text, existing docs and changelog.

## Step 3: Audit

Use sections 4 to 7 of the audit checklist.

- Lint existing user docs first; the output is evidence. With more than about 10 pages, add `--summary` and read details only for the worst files:

  ```bash
  python3 scripts/lint_docs.py <docs-folder> --inventory <repo-root>/ai/scribe/ui-strings.json --summary
  ```

  Pages without scribe front matter all fail the front-matter and required-section checks. Report that once.

- **Structure**: on-ramp, concept layer, feature-dump pages, pages that mix jobs, missing page types, coverage gaps.
- **Content**: jargon, walls of text, missing outcomes, stale or invented labels, missing warnings, AI tells.
- **Terminology drift**: the inventory's `variants`, plus one idea under different words in the app or the docs. Drift inside the app is a finding for the app team, with file and line; never change app code without asking.

## Step 4: Recommend, then wait

Write the audit and plan to `ai/scribe/<YYYY-MM-DD>-<scope-slug>.md` (`whole-app` with no scope):

1. **Summary**: 3 to 5 lines.
2. **Findings**: by severity (P1 to P4), each with a location.
3. **Doc map**: every page, grouped by type in the order readers need them (getting started, concepts, how-tos, reference, troubleshooting, FAQ only for genuinely repeated questions, glossary, release notes only with real release history). Each entry: title as a user goal or the thing's name, path, one-line purpose, and **new**, **rewrite**, **split from <page>** or **keep**. Aim for 3 to 8 concept pages for a whole app.
4. **Prioritized changes**: lost work and blocked tasks first, then the on-ramp and concept layer, then the rest.
5. **App findings** and **Questions**.

For a large run, the doc map also goes to `docs/agents/scribe-map.md` (see **Large runs**).

In chat, follow **Keep it short**: the summary, page counts, the first pages you'd write, blocking questions, and the report's path. Then **wait for approval**, unless the user said go ahead.

## Step 5: Write

Read `style-rules.md`, `ai-tells.md` and the template for each page type before writing it.

**Order**: concept pages first, because everything else links to them. Then the tutorial and how-tos, then reference, troubleshooting, FAQ, glossary, release notes. Add glossary entries as you define terms.

**Layout**: follow the folder's existing structure. Otherwise use `getting-started/`, `concepts/`, `how-to/`, `reference/`, `troubleshooting/`, with `glossary.md` and `faq.md` at the top, `release-notes/<version>.md`, and an index page (`type: index`) that leads with getting started and the concepts.

**Every page**:

- One job. If a how-to starts teaching, move the teaching to a concept page and leave a one-line "why" and a link.
- Short. Say it once. Skip optional sections that have nothing real to say. A how-to is usually under 400 words, a troubleshooting page under 700. Cut background and unlikely cases, never the warning at the point of decision or the line that answers the reader's actual fear.
- Destructive actions: warn right before the step, with "cannot" or "do not" in full. If the code doesn't show whether the loss can be undone, treat it as permanent in the warning and list the question.
- Not templated. Phrase headings for the topic, write lead-ins that carry information, and let sections be as long as they need to be, which often means unequal.
- Front matter: `title`, `type`, `summary`, `related`, `app_version`.
- Title and first sentence say what the page helps with and whom it's for.
- UI labels in bold, copied from the inventory. If you can't find a label, leave that step out and ask.
- Specialist terms named, defined on first use, linked to the glossary.
- Examples from writers' real work in the app's own domain, and from the user's situation when the request gives one ("chapter 9, edited on an iPad").
- Honest about rough edges: if something is slow, confusing or has a gotcha, say so and what to do.
- Screenshots: you usually can't take them. Where one would help, add an image reference with full alt text at the path it should live, and list it in the report. Never let an image carry an instruction the text doesn't.

**Rewriting existing pages**: keep the facts that are right and check every label against the inventory. When a feature-dump page splits up, keep the old path for the page readers most likely want, or leave a short page there that links to the new ones. Ask before deleting it.

## Step 6: Check

1. **Lint until clean.** Run `lint_docs.py` on every page you wrote or changed, with the inventory (plus `--glossary`, `--desktop` or `--h1-from-front-matter` as needed). Fix every error by rewriting the sentence, not by dodging the pattern. Fix warnings that are right. Length and readability advisories are prompts to cut. If a rule is wrong for one case, leave it and say why in the report.
2. **Review pass.** Spawn fresh `general-purpose` subagents in parallel, each with the brief in `review-pass.md`, one page (or a how-to plus its concept page) and a persona fitted to it. Give them only page paths, never the code, inventory or your notes. Review tutorials, concept and troubleshooting pages and the most-used how-tos. Skip reference and glossary.
3. **Fix** what the reviewers found and re-lint those pages. A reviewer confused by something the app does confusingly is an app finding.

## Large runs

A full manual for a large desktop app won't fit in one pass, and a 150-row plan is too much to read in chat. Split the work into areas and phases, and keep the state in a file so any run can stop and resume.

**Areas.** Divide the app the way a writer meets it: main windows and panels, top-level menus, settings panes, and big workflows (sync, export, collaboration). Each area is a unit for planning, approval and writing.

**The doc map file.** `docs/agents/scribe-map.md`, committed so the team can see progress and any session can continue:

```markdown
# Doc map

Folder: guide/ · App version: 4.2 · Updated: 2026-12-04

| Page | Type | Area | Phase | Status | Notes |
|---|---|---|---|---|---|
| concepts/snapshots.md | concept | Revision | 1 | reviewed | |
| how-to/export-epub.md | how-to | Export | 3 | planned | |
| troubleshooting/sync-conflict.md | troubleshooting | Sync | 2 | written | Waits on Q2 |

## Open questions

1. (Q2) Can a version discarded in a sync conflict be recovered? Blocks: troubleshooting/sync-conflict.md
```

Status is only `planned`, `written` or `reviewed`, so anyone can scan which pages exist. Open questions live in the map's own **Open questions** section (the map is committed; the report in `ai/` isn't), and the Notes column points to them. Update the map as each page changes, so an interrupted run loses nothing. On `continue`, read the map, check whether any questions were answered, and pick up at the first page that isn't `reviewed`.

Between phases, the index links only to pages that exist. Add links as pages land.

**Phases.**

1. **Foundation**, written by you: the index, the getting-started tutorial, the concept pages and the glossary. These set the voice and the terms every other page uses. Then **stop**, even after "go ahead" (unless the user said not to stop at all): ask the user to read two or three of these pages and confirm the voice and names. Fixing them now is cheap; fixing them after 100 pages is not.
2. **Lost work and recovery**: troubleshooting and how-tos for deleting, restoring, sync conflicts, backups.
3. **Areas**, in priority order, by writer subagents (below).
4. **Reference, FAQ and release notes**, then the whole-set check.

After the foundation check, keep going through the phases without stopping, unless a blocking question comes up. Report briefly at the end of each phase, or when the session is getting long, and say `continue` will resume.

**Writer subagents.** For phase 3, hand each area (or up to about 8 of its pages) to a `general-purpose` subagent with the brief in `writer-brief.md`. Run three or four at a time. They return 10-line summaries, not pages, so your context stays free for coordination. When each returns, update the map, add their glossary terms to the glossary yourself (one owner keeps definitions consistent), and queue their questions. Small areas you can write yourself.

**Whole-set check**, at the end and after each large phase:

- `lint_docs.py <folder> --inventory ... --summary`: 0 errors, and no `missing-link-target` warnings once every planned page exists.
- One consistency reviewer, a fresh subagent given the index, the glossary and a sample of pages from different areas, asked one question: does the set ever call one thing by two names, or contradict itself? Fix what it finds everywhere it occurs.
- The review pass on the foundation pages, recovery pages and the top how-tos of each area. Don't review every page of a 150-page manual.

## Report

The report file holds everything. Append to it under `## Changes`: pages created, rewritten, split or left alone; lint before and after; review findings and what you changed; app findings with file and line; open questions; screenshots needed (path and what each should show).

The chat reply follows **Keep it short**: what changed (counts and the folder), lint status, blocking questions, the next step, and the report's path. End with one line for what only a person can do: take screenshots each release, check titles against the words readers use in support email and searches, and watch a few real users try the top tasks.
