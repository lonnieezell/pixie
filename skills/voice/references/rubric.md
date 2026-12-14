# Voice rubric

The checks `voice` rates a page against. The question behind all of them: would a reader who uses AI tools every day believe a person who knows this business wrote this page? [research/](research/) has the sources. In short:
- Experienced readers spot generated copy by its vocabulary, its structure, its lack of originality, its quotes and its tidy endings (Russell et al. 2025).
- Readers trust copy less when they suspect a machine wrote it, most of all emotional copy such as about pages and founder notes (Kirk & Givi 2025).
- The fix that holds up is specific, first-hand, true detail. Swapping synonyms doesn't hold up.

Nothing here proves who or what wrote a page, so never say a page *was* written by AI. Say it *reads as generated* and name the tell. And never promise that a change will lift conversion: no study shows that removing tells does.

Rate every check `pass`, `partial`, `fail` or `na`. `na` is allowed only where the **N/A ok** column says `yes`, for the reason it gives. A lens score is `round(10 × (passes + ½ × partials) / checks rated)`. The script works it out, so never write one yourself.

## How to weigh the scan

`scan.json` lists leads, not verdicts. Each hit is a phrase or shape that is common in generated copy. Your job is to judge each one in its place:

- **Density, not presence.** One em dash, one group of three or one "rather than" proves nothing. Humans use all of them. A tell matters when it clusters: three or more different tells in one section (`clusters` in `scan.json`), or a page rate over the limit (`flags`).
- **Some hits are defects on their own:** chatbot residue, a placeholder or a markup leak on the live page (`tells.residue`). Any one of them is a fail.
- **Dismiss the hits that are fine**, with the reason. For example: "robust" in a spec table about waterproofing, a deliberate contrast against a belief the reader really holds, or a triad of three distinct concrete things. Put them in `dismissed`.
- **Weak words** (`tells.vocab-weak`) are ordinary marketing words that 2026 models overuse. Never rate a check down for them alone.
- **The house style wins.** If `context.md` says em dashes or Title Case are house style, they aren't tells.
- **A generated page is often clean of vocabulary.** Copy that an AI only edited, or that someone scrubbed by hand, may have no hits at all. Then the `specific` and `shape` checks carry the judgment.

## Lens 1: Generated patterns (`tells`)

| ID | Check | Sources | N/A ok |
|---|---|---|---|
| `tells.residue` | No chatbot residue ("I hope this helps", "Certainly!"), placeholders ("[Company Name]", "lorem ipsum"), Markdown that renders literally, or AI tracking parameters in links. | Wikipedia Signs of AI writing | no |
| `tells.vocab` | Marker words and puffery ("seamless", "elevate", "a testament to", "vibrant", "unlock") are rare. Where one appears, it stands for a real claim the page backs up. | Kobak et al. 2025; Juzek & Ward 2025; Russell et al. 2025 | no |
| `tells.constructions` | No reflexive structures: "not just X, it's Y" and its masked forms ("Real X. Not Y.", "The real story is"), trailing "-ing" clauses that tack on significance (", ensuring a seamless…"), or "serves as" in place of "is". At most one deliberate contrast per section, and only against a belief the reader really holds. | Reinhart et al. 2025 (participial clauses 5×); Zamaraeva et al. 2026 (antithesis) | no |
| `tells.formula` | No stock marketing formulas: "Unlock the power of", "Your all-in-one platform", "X, reimagined", "Say goodbye to", "Ready to get started?", "We take security seriously", "Our mission is to empower", "a team of passionate professionals". | Practitioner consensus (research/marketing.md §3) | no |
| `tells.signposting` | No throat-clearing or summary: "In today's fast-paced world", "Whether you're a…", "When it comes to", "It's worth noting", "Let's dive in", "In conclusion", "Additionally,", or a stack of hedges. | Wikipedia; Russell et al. | no |
| `tells.attribution` | No vague authority ("Studies show", "Experts agree") with no source named, and no inflated significance ("plays a pivotal role", "transforming the way teams work") with no proof. | Wikipedia | no |

## Lens 2: Sameness (`shape`)

| ID | Check | Sources | N/A ok |
|---|---|---|---|
| `shape.rhythm` | Sentence and paragraph lengths vary with what they carry, and sentences don't keep opening with the same word. Use `metrics` in `scan.json`: a sentence-length CV under 0.45 is flat. The measure is weak evidence, so let what you hear decide. | Graphite 2026; NeurIPS-W 2026 burstiness | yes, when the page has fewer than 20 prose sentences (`sentence_cv` is null) and reads fine |
| `shape.lists` | Lists earn their items. Not every list has three items, the items aren't interchangeable ("Boost productivity. Streamline workflows. Drive growth."), and there are no runs of stacked fragments ("Fast. Simple. Secure."), bold-label-colon bullets as the only list shape, or emoji as decoration. A triad of three distinct concrete things passes. | Wikipedia; Russell et al.; classical rhetoric | yes, when the page has no lists or groups of three |
| `shape.sections` | Sections are as long as their content needs. No grid of matching cards (icon, two-word title, one-line blurb of the same length), no heading echoed by the first sentence, and no mix of heading cases. | Russell et al. (formatting); research/marketing.md §3.4 | no |
| `shape.edges` | The page and its sections start with the point and end on a next step or a fact. Not a scene-setting run-up, not a recap of what was just said, not a "the future is bright" flourish. | Russell et al. (introductions, conclusions) | no |
| `shape.punctuation` | Punctuation sounds natural. Dashes aren't the all-purpose connector (several per paragraph, two in one sentence). Copy that only ever uses commas and full stops, with no colon, aside or question, is a newer tell too. About 3 dashes per 1,000 words is normal human web copy. | Freeburg 2026; Wikipedia (2026 note) | no |

## Lens 3: Specific and true (`specific`)

| ID | Check | Sources | N/A ok |
|---|---|---|---|
| `specific.visualize` | Headlines and key claims are concrete enough to picture: a thing, a person, a moment, a number. | Harry Dry rule 1; Packard & Berger 2021 | no |
| `specific.falsify` | Key claims could be proven true or false: numbers, timeframes, named things. Claims that can never be wrong ("Streamline your workflow") fail. | Harry Dry rule 2 | no |
| `specific.only-us` | The headlines, subheads and key claims couldn't sit on a competitor's site unchanged. | Harry Dry rule 3 | no |
| `specific.quotes` | Testimonials and quotes sound like distinct people, not like the page's own voice. They're attributed with a full name and a role or company, and say something specific. A stock name ("Sarah K., Marketing Manager") or a glowing generic line fails. Vague trust claims ("Trusted by thousands") with no source fail too. | Russell et al. (quotes 22%, names 12%); FTC 16 CFR 465 | yes, when the page has no quotes, testimonials or trust claims |
| `specific.first-hand` | At least one detail only the owner would know: how the thing is made or delivered, a real customer moment, a real mistake, an honest limit. | Google helpful-content guidance (Experience); Ogilvy | yes, when the page is legal text or reference material |

## Lens 4: Sounds like them (`voice`)

| ID | Check | Sources | N/A ok |
|---|---|---|---|
| `voice.match` | It matches the voice profile in `context.md`: its traits, its mechanics (person, contractions, heading case, punctuation habits) and its never-use words. | Mailchimp, Atlassian and NN/g voice guides | yes, when `context.md` has no voice profile |
| `voice.person` | It sounds like a person with a point of view: an opinion, who it's not for, a trade-off. Not a page that agrees with everyone. | Russell et al. (originality, tone); Ein-Gar et al. 2012 (blemishing) | no |
| `voice.tone` | The tone fits the page and the reader's situation. It isn't the same upbeat pitch in every sentence, and the enthusiasm is earned by a fact. Emotional pages (about, founder notes, thank-yous) sound authored by a named person. | NN/g tone dimensions; Kirk & Givi 2025 | no |
| `voice.plain` | Plain words and concrete verbs: "use", not "leverage"; "helps", not "empowers". Contractions where the voice allows them. Body copy around grade 9 or below (`metrics.grade`). | GOV.UK words to avoid; NN/g; Morkes & Nielsen 1997 | no |

## Lens 5: Line-level selling (`sell`)

Rate this lens only when the page's job in `context.md` is to sell (`sell`). For any other job, rate every `sell` check `na`. Positioning, page structure, proof strategy and the StoryBrand story belong to `pitch`, not here.

| ID | Check | Sources | N/A ok |
|---|---|---|---|
| `sell.headline` | The headline and subheads say what it is and what changes for the reader, in words a customer would use. They aren't a slogan or a formula. | Copyhackers; Harry Dry | yes, when the page's job isn't to sell |
| `sell.so-what` | Every feature line states, or clearly implies, what the reader gains. | Copyhackers So What; FAB | yes, when the page's job isn't to sell |
| `sell.you` | It talks to the reader more than about the company. | SB7; Harry Dry | yes, when the page's job isn't to sell |
| `sell.customer-words` | It uses the customers' own words from `context.md` for their problem and the outcome they want. | Copyhackers review mining; JTBD | yes, when the page's job isn't to sell, or `context.md` lists no customer words |
| `sell.cta` | Calls to action name the next step and what the reader gets ("Start my 14-day trial"), not "Ready to get started?", "Learn more" or "Submit". | Copyhackers; NN/g | yes, when the page's job isn't to sell |

## Severity

| Level | Meaning |
|---|---|
| S1 | A defect a visitor will notice at once: residue, a placeholder or a markup leak; a testimonial that looks invented; a claim that contradicts a verified fact in `context.md` ("thousands" when the verified count is 380); the first screen reads as generated (a formula headline plus a cluster of tells). |
| S2 | A section that reads as generated (a cluster of 3 or more tells), a formula headline, or generic emotional copy on an about or founder page, where suspicion costs the most trust. |
| S3 | A single tell in body copy, flat rhythm, interchangeable list items, a vague CTA. |
| S4 | Polish. |

## Rewrite slots

A finding that needs new copy names its slot kind. The skill turns it into a slot name such as `F3.body`.

| Slot kind | What it holds | Word limit | Judged on |
|---|---|---|---|
| `headline` | a page or section heading | 12 | human, specific, voice, sell |
| `subhead` | the line under a headline | 30 | human, specific, voice, sell |
| `cta` | a button or link label | 5 | human, voice, sell |
| `body` | a paragraph or a few | 1.3 × the current length, or current + 8 words | human, specific, voice |
| `list` | a list's items, one per line | same rule as body | human, specific, voice |

`sell` drops out of every slot's lenses when the page's job isn't to sell, and `body` and `list` add it when it is. Quoted speech and testimonials are never a slot: their words aren't ours to change.

A passage that should probably be deleted is still a `body` or `list` slot, not a slot-less finding. Deleting it then runs as one candidate against rewrites, so the judge decides whether the page is better without it or with a version built from real material. The page's `<title>` is a `headline` slot and its meta description a `subhead` slot: `page.md` shows both at the top, and the scan lints them.
