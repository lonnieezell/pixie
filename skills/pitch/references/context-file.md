# The pitch context file

`docs/agents/pitch.md` in the target repo holds what a page can't say about itself. Each run reads it, so the questions are asked once per project, not once per run. The critic and the judge see a copy of it as `context.md`. Never put secrets or personal data in it.

Draft it from what the repo and the site already say (the README, the existing copy, the pricing page, testimonials in the code). Then ask the user to confirm or correct it, rather than asking them to write it from nothing.

## Format

```markdown
# Pitch context

Updated YYYY-MM-DD.

## Offer

What is sold, its kind ("bookkeeping software for small creative studios"), how it's priced, and the main promise.

## Audience

- **Best-fit customer:** who it's for, specifically, and who it isn't for.
- **Market:** B2C, B2B with one buyer, or B2B with a buying group. If a buying group, list the roles (economic buyer, user, technical, procurement).
- **Technical or financial audience:** yes or no. (Yes loosens the reading-grade target to 9.)
- **Stage:** live with customers, or pre-launch with none yet.

## Market

- **Competitors and alternatives:** named competitors, plus what buyers do instead (spreadsheets, an accountant, nothing).
- **Crowded or skeptical market:** yes or no, and why.

## Customer words

Exact phrases from reviews, interviews, support tickets or sales calls, each with its source. Leave the section empty if there are none: the skill then rates `copy.customer-words` `na` and won't write in the `customer` angle.

## Verified facts

Numbers, customer names, awards, guarantees and prices that are true and may appear in copy, each with where it comes from. Rewrites may use these and nothing else.

## Voice

How the brand sounds, and words it never uses.

## Pages

| Page | URL path | Goal (primary CTA) | Traffic source | Awareness level |
|---|---|---|---|---|
| Home | `/` | Start a free trial | organic search, word of mouth | solution aware |
| Pricing | `/pricing` | Start a free trial | site navigation | product aware |
```

Awareness levels are `most aware`, `product aware`, `solution aware`, `problem aware` and `unaware` ([methods.md](methods.md), **Fit**). "Don't know" is a fine answer: leave the cell empty, and the checks that need it are rated `na`.

## The run's context.md

For each page run, copy the whole file to `RUN/context.md` and add one line at the end that names the page's row: `This page: Home (/)`. For a page with no row, add a row first: ask the user for its goal, and leave traffic and awareness empty if they don't know.
