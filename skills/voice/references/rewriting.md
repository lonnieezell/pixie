# Rewriting

How to write rewrite variants that read as a person wrote them, without losing a fact or inventing one. The judge is blind, and a script gates every variant first (`voice.py variants`), so a variant that breaks a rule below is wasted work.

## The one move that matters

Most fixes come down to replacing the generic with the specific: the number, the name, the mechanism, the example. Ogilvy's best-known line ("At 60 miles an hour the loudest noise in this new Rolls-Royce comes from the electric clock") was found in an engineer's report, not made up. Specific copy comes from real material.

So, for each passage:
1. Ask what it is actually claiming. Write that down in plain words first.
2. Look for the fact that proves it: elsewhere on the page, in the context file's verified facts, or in the customer words.
3. If the fact exists, say the claim with it. If it doesn't, either cut the claim or leave a visible placeholder, `[NEEDS: a real customer quote about tax time]`, and add a question for the owner to the report.

The fix is almost never a synonym. "Seamless" becoming "smooth" keeps the empty claim and only moves the tell.

## Angles for variants

Write each variant from a different angle, choosing the angles that suit the slot:

| Angle | What it does | Good for |
|---|---|---|
| `plain` | Says the claim directly, in the fewest plain words. | any slot |
| `specific` | Leads with the fact, number or mechanism that proves the claim. | headlines, body |
| `customer` | Uses the customers' own words for the problem or outcome, as the page's own phrasing. Only when the context lists customer words. Putting them in quote marks or under a name makes them a testimonial, which needs the customer's permission: use a `[NEEDS: permission to quote …]` placeholder and an owner question instead. | headlines, subheads |
| `first-hand` | Uses a detail only the owner would know: how it's made, a real moment, an honest limit. Only from real material. | body, about pages |
| `opinion` | States the brand's point of view or who it's not for. | subheads, body |
| `cut` | Deletes the passage (`"text": ""`), or keeps only its one sentence that carries information. The current copy may simply not need to exist. At most one empty cut per slot. If it wins, the fix removes the element. | body, list |
| `voice` | Rewrites in the voice of the reference passages: their rhythm, their person, their humour. | any slot |

## What a variant must keep

- **Every number, price, date, name, guarantee and limit** in the current copy. The gate drops any variant that loses a number from the current text or one of the slot's `keep` items. Keep numbers as digits: "Fourteen days" counts as losing the 14. If a number really should go, make that a direct fix the user agrees to.
- **Quoted speech, word for word.** Testimonials and attributed quotes are never rewritten. The gate checks this.
- **The meaning.** A variant that reads better but promises something different doesn't fix the finding.

## What a variant must not do

These are the traps that de-AI rewriting falls into. Each one swaps one tell for another, or does worse damage:

1. **Swap punctuation for punctuation.** A dash replaced with a semicolon, a colon reveal or ", and" is the same sentence with a new tic. Rewrite the sentence instead.
2. **Mask a contrast.** "Not just X, it's Y" rewritten as "Real X. Not Y.", "This isn't about X. It's about Y." or "The real story is Y" is still the same construction.
3. **Swap synonyms for marker words.** "Delve" to "dig into", "crucial" to "vital". Rewrite the claim instead.
4. **Kill every triad and parallel.** The fault is padding, not the number three. Three distinct concrete things are fine.
5. **Drive dashes, formality or transitions to zero.** Human web copy averages about 3 dashes per 1,000 words, and correct grammar isn't a tell.
6. **Invent specifics to sound human.** No new numbers, customers, quotes, logos, awards, ratings, dates or anecdotes, and no first-person voice the source didn't have. This is the worst trap: the FTC's rule on fake reviews (16 CFR 465) bans invented testimonials outright.
7. **Inject imperfection.** No typos, filler words ("just", "really"), fake casualness, slang or extra exclamation marks.
8. **Dumb it down or chop it up.** Plain isn't childish, and a run of fragments ("Simple. Fast. Yours.") is its own tell.
9. **Flatten a real voice.** When a passage already sounds like a person, leave its quirks alone. Spend the effort on the sections that read as generated.
10. **Reword legal copy, prices or guarantees.** Those are direct fixes, with the user's say-so, never a contest.

Write the target positively in your own head ("short declarative sentences, one concrete detail each, the way the reference passages sound"). A list of banned things tends to come back as its near neighbours.

## Direct fixes

Some fixes have only one right text, so they skip the contest:
- deleting residue, a placeholder or a markup leak;
- replacing "serves as" with "is", or "boasts" with "has";
- deleting a signposting phrase ("It's worth noting that") when the sentence works without it;
- one heading case across the page;
- replacing a claim that contradicts a verified fact with the fact itself ("Trusted by thousands" → "380 practices use us", when 380 is the verified count), so a false claim is never left live because the slot cap ran out;
- removing an AI tracking parameter from a link.

Run `voice.py lint --text "…" --placeholders-ok` on each direct fix's new text before you list it.

## Claims that need a qualified reviewer

When a page makes health, safety, sustainability, financial or investor claims, say in the report that a qualified person must review the final text after the last AI edit. The EU's AI Act guidelines (July 2026) exempt edited advertising copy from AI labelling, but not those claims, and a review only counts if it comes after the last change.

## Questions for the owner

Every `[NEEDS: …]` placeholder becomes a question in the report's **Owner questions** list, most useful first:
1. Customer words: 10–30 verbatim snippets from reviews, tickets or calls. Typos are fine.
2. Numbers you'd defend if a customer asked how you know.
3. One specific customer story: who, before, the moment it went wrong, what changed.
4. Why you started: the real event, not the mission statement.
5. Who it's not for, and what it deliberately doesn't do.
6. First-hand details: how it's made, tested or delivered, and mistakes you've learned from.
7. Proof you have permission to show: named logos, certifications, press.
