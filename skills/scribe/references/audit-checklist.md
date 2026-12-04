# Audit checklist

Criteria for steps 1 to 3 of scribe: finding the user docs, gathering inputs, and auditing what's there.

## Contents

1. Docs folder discovery
2. Classifying a folder
3. Inputs to gather
4. Structure audit
5. Content audit
6. Terminology drift
7. Severity

## 1. Docs folder discovery

Look for every place documentation might live. Search the whole repo, not just the root, since monorepos keep docs beside each app.

- Folders: `docs/`, `doc/`, `documentation/`, `guide/`, `guides/`, `help/`, `manual/`, `user-guide/`, `handbook/`, `support/`, `wiki/`, `kb/`.
- Site generator configs, and the folder each one points at:
  - MkDocs: `mkdocs.yml` (`docs_dir`, default `docs/`)
  - Docusaurus: `docusaurus.config.*` (the `docs` plugin `path`, default `docs/`)
  - VitePress: `.vitepress/config.*` (its parent folder)
  - Starlight: `astro.config.*` with `@astrojs/starlight` (`src/content/docs/`)
  - mdBook: `book.toml` (`src`, default `src/`, with `SUMMARY.md`)
  - Jekyll: `_config.yml` (often `docs/` for GitHub Pages)
- Help inside the app: `*.help` bundles, `Resources/Help/`, `*.lproj/*.html`, Android `assets/help/`, in-app Markdown or HTML help folders, onboarding screens with long text.
- Ignore pixie's own agent files: `docs/agents/`, `docs/design/`, `ai/`, `.claude/`.

## 2. Classifying a folder

Read a sample of pages (titles, first paragraphs, a few headings) before deciding. File names alone mislead.

| Signal | Developer-facing | User-facing |
|---|---|---|
| Titles | "Architecture", "ADR-012", "API", "Setup", "Deploying", "Contributing" | Goals: "Export your manuscript", "Get started", "Recover a deleted scene" |
| Vocabulary | install dependencies, build, migration, endpoint, PR, branch, schema, env var, CI | UI labels in bold, scenes, chapters, projects, "you" doing tasks in the app |
| Content | Code samples, shell commands, config files, diagrams of modules | Screenshots, menu paths, FAQs, troubleshooting by symptom |
| Audience | People changing the app | People using the app |

Result per folder: **user-facing**, **developer-facing**, or **mixed** (both kinds of page, or one page doing both jobs).

Decision:

- **Exactly one candidate, and it's clearly user-facing**: use it. Say which and why in one line, then continue.
- **More than one candidate** (even when only one looks user-facing), or **the only candidate is mixed or developer-facing**: stop and ask. List each candidate with a one-line description of its contents and your guess, and offer a new user-facing folder (`user-guide/` or `help/`) as an option.
- **Nothing found**: propose `user-guide/` (or `help/` if the app already says "Help"), and ask before creating it.

Never write user docs into a developer-facing folder. Never move, rename or delete existing docs without approval. When user pages sit next to developer pages, audit only the user pages. You may list developer pages that contain user-facing content (a README section on "Using the app", a setup page that explains a settings screen) and suggest moving that content.

## 3. Inputs to gather

Read the code. Don't guess. Anything you can't find, ask about.

- **UI-strings inventory**: run `scripts/extract_ui_strings.py`. Then skim the views for the scope by hand, because the extractor misses strings built at runtime. Note labels that appear in more than one form.
- **Features and flows in scope**: entry points (menus, toolbars, context menus, shortcuts, settings panes), what each saves or changes, and where the result shows.
- **User roles**: who can do what (owner vs collaborator, game master vs player, admin vs member). Look for permission checks.
- **Platforms and versions**: minimum OS, app version (Info.plist `CFBundleShortVersionString` or `MARKETING_VERSION`, `package.json`, `composer.json`, `Cargo.toml`, `tauri.conf.json`), platform differences (Mac vs iPad, web vs desktop).
- **Hardware and accounts**: iCloud or other account sign-in, MIDI devices, audio interfaces, printers, storage limits.
- **Destructive or irreversible actions**: delete, empty trash, roll back, replace on sync, overwrite on export. Note what is recoverable and how (trash, auto-snapshot, backups), from the code, not from assumptions.
- **Error messages**: exact text, what triggers each one, and what fixes it.
- **Existing docs, release notes, changelog, README, in-app onboarding text, support macros** if they exist in the repo.

## 4. Structure audit

| Finding | What it looks like |
|---|---|
| No on-ramp | No getting-started or tutorial page; a new user lands on reference. |
| No concept layer | Pages explain "how" but never "what it is" for the app's core ideas (project, binder, snapshot, sync). Readers can follow steps but can't predict what will happen. |
| Feature-dump organization | Pages named after UI panels ("The Inspector Panel", "Preferences") that list every control, instead of pages named after reader goals. |
| Pages that mix jobs | A how-to that stops to teach; a concept page with numbered steps; a reference page with narrative; an FAQ that holds whole procedures. |
| Missing page types | No troubleshooting for known errors; no glossary although the app has specialist terms; no release notes although versions change behaviour. |
| Junk-drawer FAQ | Questions nobody asked, or answers that should be pages. |
| Reference without anything in front of it | A long manual with no tutorial or concept pages before it (the "900-page manual" problem). |
| Orphans and dead ends | Pages nothing links to; pages with no next step or related links. |
| Coverage gaps | Features, settings or error messages in the code with no page. Destructive actions with no warning. |

## 5. Content audit

| Finding | What it looks like |
|---|---|
| Jargon | Developer or data words for writer concepts: "document object", "hierarchy node", "sync payload", "instance". Specialist terms used without definition. |
| Walls of text | Paragraphs over 5 sentences, sentences over 25 words, no headings for a screen or more. |
| Missing outcomes | Steps with no visible result; how-tos with no "Result"; tutorials with no "what you just made". |
| Stale or invented labels | Bold labels that don't match the inventory. Menu paths that no longer exist. |
| Missing warnings | A destructive step with no warning before it, or a warning after the step. |
| Buried answer | The first sentence doesn't say what the page helps with or whom it's for. |
| AI-writing tells | Anything in [ai-tells.md](ai-tells.md). Run the linter on the existing pages; its output is evidence for the audit. |
| Accessibility | Images without alt text, directional or colour-only references, instructions only in video. |
| Translation hazards | Idioms, culture-specific references, ambiguous pronouns. |

## 6. Terminology drift

One feature with several names. Check both the app and the docs.

- **In the app**: the inventory's `variants` list (labels that differ only by case or punctuation), plus the same concept under different words ("Snapshot" in the Inspector, "Version" in a menu; "Export" in a toolbar, "Compile" in a window title). Report these as findings for the app team. Never change app code without asking.
- **In the docs**: a page calls it "Trash", another "Bin", another "Deleted items". Pick the name the reader sees while doing the task.
- **Between the two**: docs using an old name the UI no longer shows.

For each drift, the report gives the variants, where each appears (file and line), and a recommendation.

## 7. Severity

Rank audit findings so the plan starts with what hurts readers most:

- **P1**: can cause lost work or a blocked task. Missing or wrong warning before a destructive action; invented label on a recovery page; no troubleshooting for a data-loss error.
- **P2**: readers fail or give up on a common task. No on-ramp; no concept page for a core idea; feature-dump pages for the main workflow; stale labels.
- **P3**: readers succeed with effort. Jargon, walls of text, missing outcomes, terminology drift.
- **P4**: polish. Style and AI tells on otherwise sound pages.
