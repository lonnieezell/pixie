# The voice file

`docs/agents/voice.md` in the target repo says how the brand sounds and which facts copy may use. Each run reads it, so the questions are asked once per project. The reader and the judge see a copy of it as `context.md`. Never put secrets or personal data in it.

If `docs/agents/pitch.md` exists, `pitch` already holds the audience, the customer words and the verified facts. Don't copy them into this file. The run's `context.md` takes those sections from `pitch.md` (see the last section).

## Building the profile

A voice comes from the brand's best human writing, not from its hero copy, which is often the most generic text on the site. Infer it before you ask about it:

1. **Collect candidates** that are least likely to be generated or templated: older blog posts with a byline, founder notes, changelogs, the README, support replies, emails or docs the owner wrote. Customer reviews are customer words, not the brand's voice, so keep them apart.
2. **Lint them** with `voice.py lint --text "…"`. Pick the 3–5 passages with the fewest tells that also pass Harry Dry's tests: you can picture them, they could be false, and nobody else could say them.
3. **Place the voice on NN/g's four dimensions** (formal↔casual, serious↔funny, respectful↔irreverent, matter-of-fact↔enthusiastic), 1–5 each, with a quoted line as evidence.
4. **Write 3–4 traits as "X but not Y"** (Mailchimp's format), each with a short example from the passages.
5. **Note the mechanics:** person (we, I, you), contractions, heading case, the Oxford comma, dashes, how often it jokes, signature words, words it never uses.

If the site has no human-sounding text at all, say so and ask the owner for 2–3 things they wrote themselves: an email, a post, a talk transcript. Don't invent a voice.

## Format

```markdown
# Voice

Updated YYYY-MM-DD.

## Profile

- **Traits:** plainspoken but not blunt; warm but not gushing; dry humour, rarely.
- **Dimensions (1–5):** casual 4, funny 2, irreverent 2, enthusiastic 2.
- **Mechanics:** "we" for the company and "you" for the reader; contractions; sentence-case headings; Oxford comma; dashes are house style (yes/no); emoji (never).
- **Signature words:** words the brand really uses, with where.
- **Never:** words it never uses ("solutions", "synergy").

## Reference passages

3–5 passages of the brand's best human writing, each with its source (file or URL). Rewrites borrow their style, never their facts.

## Raw material

Only when `docs/agents/pitch.md` doesn't exist:
- **Verified facts:** numbers, names, prices, guarantees and awards that are true and may appear in copy, each with its source. Rewrites may use these and nothing else.
- **Customer words:** exact phrases from reviews, tickets or calls, each with its source.

## Pages

| Page | URL path | Job | Notes |
|---|---|---|---|
| Home | `/` | sell | |
| About | `/about` | sell | founder story; emotional |
| Terms | `/terms` | legal | |
```

The **Job** is one of `sell` (persuade someone to take an action), `explain` (help articles, docs, blog posts that teach), `legal`, or `support`. Only `sell` pages are rated on the `sell` lens and judged on it in rewrites. Pages that explain still have to sound human.

## Scan settings

House style beats the tell list. Map the profile's mechanics to `--allow` for `voice.py scan` and `voice.py variants`:

| The profile says | Pass |
|---|---|
| Dashes are house style | `em-dash` |
| Title Case headings | `title-case` |
| The brand positions itself with "not X, but Y" on purpose | `contrast` (still one per section at most) |
| Triads are a deliberate device | `triads` |

## The run's context.md

For each page run, write `RUN/context.md`:
1. the whole voice file;
2. if `docs/agents/pitch.md` exists, its **Audience**, **Customer words** and **Verified facts** sections, under a line that says they come from it;
3. one line naming the page's row, such as `This page: About (/about), job: sell`.

For a page with no row, add a row to the voice file first. Ask the user for the job only if it isn't obvious from the page.
