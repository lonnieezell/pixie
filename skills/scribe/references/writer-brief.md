# Writer brief

The brief for a writer subagent in a large run. One writer takes one area (or part of one) from the doc map, at most about 8 pages. The main agent keeps the glossary, the map and the user conversation; writers only write their pages.

## What to send

- **The pages**: for each, the path, title, type and one-line purpose from the doc map.
- **The area's code**: the source paths for this area (views, settings, error enums), so the writer reads the code for its pages and nothing else.
- **Paths to read before writing**: `references/style-rules.md`, `references/ai-tells.md`, the template for each page type in `references/templates/`, the glossary page, and the concept pages this area rests on. Send paths, not contents.
- **The inventory path** and the exact lint command, including `--desktop` and `--h1-from-front-matter` if the config calls for them.
- **The audience paragraph** from SKILL.md ("The reader").
- **The rules below.**

## Rules for the writer

1. Every bold label comes from the inventory or the code. Search the inventory with `grep`; don't read it whole. If a label isn't there, leave the step out and list the question.
2. Don't guess facts the code doesn't show (defaults, where files go, what syncs). Leave them out and list the question.
3. Write only your pages. Don't edit the glossary, the map, the index or other areas' pages. If you need a new glossary term, link to where it will be (`../glossary.md#term`) and list the term with a one-line definition in your reply.
4. Link to concept pages and sibling pages by their paths in the map, even if they don't exist yet.
5. Lint your pages until they have 0 errors. Treat length and readability advisories as prompts to cut.
6. Keep pages short: say it once, skip optional sections with nothing real to say, phrase headings for the topic.

## What the writer returns

At most 10 lines, in this shape:

```
Area: <name>
Written: <n> pages (<paths, comma-separated>)
Lint: 0 errors, <n> warnings (<rules>)
Glossary terms needed: <term: one-line definition; ...> or none
Questions: <numbered, each one line> or none
App findings: <label drift or confusing UI, with file:line> or none
```

The main agent copies questions and app findings into the report and updates the map. Keeping this short is what lets one run cover a large app.
