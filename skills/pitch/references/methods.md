# The methods behind pitch

Why each lens exists, where its checks come from, how strong the evidence is, and how the skill settles disagreements between methods. Read this when a user asks "why does it say that?", when you write rewrite variants, or when you change [lenses.md](lenses.md). The full research notes, with every source and what couldn't be verified, are in [research/](research/).

**No method here has controlled evidence that it raises conversion.** The strongest evidence is about how people read pages (NN/g) and how readability correlates with conversion (Unbounce's 41,000-page benchmark). Everything else is practitioner experience, mostly from people who sell training in their own method. So the skill treats the methods as lenses, not laws. Every check names its source, and the report never claims a change will lift conversion.

## Evidence grades

- **A**: peer-reviewed, or a large dataset with a stated method.
- **B**: vendor data or A/B tests with numbers, not independently replicated.
- **C**: a practitioner framework or opinion.

## StoryBrand SB7, the backbone (C)

Donald Miller, *Building a StoryBrand* (2017; the 2.0 edition of January 2025 keeps the same framework). The customer is the hero, and the brand is the guide.

- **The seven parts:**
  1. *A character* who wants one thing.
  2. *Has a problem*: a villain (one root cause), plus three layers: external, internal and philosophical. "Companies sell solutions to external problems, but people buy solutions to internal problems."
  3. *Meets a guide* who shows empathy and authority (testimonials, statistics, awards, logos).
  4. *Who gives them a plan*: a process plan (about 3 steps) and/or an agreement plan (promises that remove fear).
  5. *And calls them to action*: a direct CTA ("Buy now", "Schedule a call") and a transitional one (a free guide, a sample, a trial).
  6. *That helps them avoid failure*: the stakes, "like salt", meaning a little.
  7. *And ends in success*: an external result, status, or self-realisation.

  Under it all runs an identity transformation, from → to.
- **BrandScript levels:** there are BrandScripts for the overall brand, a division and a product. A whole-site run checks that the product scripts fit the brand script (`site.scripts`).
- **Website rules:**
  - The grunt test: within about 5 seconds, can a visitor say what you offer, how it makes life better, and how to buy it?
  - The offer goes in the first screen, the CTAs are obvious, the images show success, and the page uses few words.
- **Homepage order agencies use:** header (one-liner and CTA), stakes, value, guide, plan, explanatory paragraph, lead generator, price, footer. This order comes from agencies, not the book. Treat it as a convention.
- **One-liner:** problem → solution → result, about one problem.
- **Known weaknesses:**
  - It assumes one buyer.
  - Pages built on it can read alike, so the swap test is needed.
  - It doesn't create positioning or a point of view.
  - It says nothing about speed, accessibility or mobile layout.

## First impression (A− for the reading data)

- **NN/g:**
  - People decide to leave within 10–20 seconds (Liu, White & Dumais, SIGIR 2010, about 206,000 pages).
  - 57% of viewing time goes to the first screen, and 74% to the first two (2018, 120 users).
  - People read about 20% of a page's words (Weinreich et al., 2008).
  - People scan in a layer cake: headings and subheadings first.
- **MECLABS:** a page must answer "Where am I? What can I do here? Why should I?" in about 7 seconds (B/C).
- **Julian Shapiro:** the header must fully describe what you sell, and the hero shows the product in action (C).

## Positioning (C)

- **April Dunford, *Obviously Awesome*:** five components, in order: competitive alternatives (including doing nothing), unique attributes, value, best-fit customers, market category. A trend can be layered on top.
- **Dunford, *Sales Pitch*:** insight, alternatives, perfect world, then introduction, differentiated value, proof, objections, the ask.
- **Geoffrey Moore's statement:** *For [target] who [need], [product] is a [category] that [benefit]. Unlike [alternative], it [differentiator].* The "Unlike" slot is the one most often empty.
- **The swap test** (Dunford, Wynter, Harry Dry): put a competitor's name in. If the claim still holds, it isn't differentiation. This is the main cure for StoryBrand's sameness.
- **Andy Raskin's strategic narrative:** name an undeniable shift, show winners and losers, show the promised land without the product in it, present features as tools past obstacles, and give evidence. This is where `story.why-now` comes from.

## Proof and risk (C, with B case studies)

- **JTBD forces of progress** (Moesta, Spiek): push + pull must beat anxiety + habit. Pages usually address pull, rarely habit. Habit is the cost of switching from what the buyer uses today.
- **Copyhackers' editing sweeps:** "Prove It" (every claim gets proof) and "Zero Risk" (risk reducers near the CTA).
- **MECLABS:** anxiety is the friction a visitor feels at the point of commitment. Put the reassurance right next to it.

## Copy (B for readability, C for the rest)

- **Harry Dry's three tests:**
  - Can I visualise it?
  - Can I falsify it?
  - Can nobody else say it?

  Also: cut the "landing page words" (unlock, empower, supercharge…), adjectives and adverbs.
- **Copyhackers' 7 Sweeps:** Clarity, Voice and tone, So What, Prove It, Specificity, Heightened emotion, Zero risk. Copyhackers also mines the voice of the customer: take headlines from customers' own words in reviews and interviews.
- **Readability:**
  - Unbounce 2024: pages written at grade 5–7 converted at 11.1%, against 5.3% for professional-level copy. This is correlational, finance is the exception, and Unbounce sells page builders.
  - NN/g recommends grade 6 for homepages.
  - GOV.UK caps sentences at 25 words.
  - Handley: paragraphs of three sentences or fewer.
  - Formulas misread headlines and technical terms. So the grade is checked on body copy only, and loosens for technical or financial audiences.

## Focus and friction (C)

- **LIFT model (WiderFunnel):** a value proposition with three drivers (relevance, clarity, urgency) and two inhibitors (anxiety, distraction).
- **MECLABS heuristic, C = 4m + 3v + 2(i−f) − 2a:** the weights only rank importance. Motivation comes from the traffic, not the page.
- **Shapiro:** the nav CTA and the hero CTA make the same request.
- **Reconciling with SB7's transitional CTA:** LIFT's distraction rule argues against a second CTA. The skill keeps one direct CTA as primary, makes the transitional CTA visibly secondary, and removes unrelated exits.

## Fit (C)

- **Eugene Schwartz, *Breakthrough Advertising*:**
  - Five awareness levels decide what the page leads with: most aware → the offer; product aware → proof and mechanism; solution aware → the outcome; problem aware → the problem; unaware → identification.
  - Market sophistication: in a crowded market, a bare claim needs a mechanism or identification.
  - Copyhackers' rule from it: page length should match the awareness gap.
- **Gartner's B2B buying research** (large surveys, self-reported):
  - Buying groups run 5–16 people.
  - There are six buying jobs: problem identification, solution exploration, requirements building, supplier selection, validation, consensus creation.
  - 67% of buyers prefer a rep-free experience, so the website sells to each member of the group.

## Where the methods conflict, and the rule pitch uses

| Conflict | Rule |
|---|---|
| SB7 opens with the offer and the result; PAS, AIDA and Schwartz (for less aware visitors) open with the problem; Raskin and Dunford open with a shift or insight | The awareness level in `context.md` decides. Without one, judge clarity only and rate `fit.awareness` `na`. |
| SB7's aspirational one-liner vs. Shapiro's "fully descriptive header" | The header states the offer; the subheader can carry the transformation. |
| Copyhackers-style agitation vs. SB7's "pinch of salt" | Stakes stay short and true. Heavy or invented fear is marked down. |
| SB7's fill-in-the-blanks script vs. customer words (Copyhackers, JTBD) | When customer words exist, they win. |
| SB7 keeps the guide after the stakes; Copyhackers puts trust first in skeptical markets | When the context says the market is crowded or skeptical, proof in the first screen is allowed and counts for `story.guide`. |
| SB7's single hero vs. B2B buying groups | One hero per role or product page. The homepage carries the shared message and routes visitors. |
| Dunford's differentiated features vs. SB7's "don't talk about yourself" | Features are welcome when each one is tied to the customer's outcome (`position.value-link`). |
| Harry Dry's falsifiability vs. SB7's empathy and philosophical lines | Dry's tests apply to claims and headlines only. |

## Choosing angles for rewrite variants

Each angle is a different method's idea of what the copy should lead with. Variants written from different angles give the judge real alternatives, not five wordings of one idea. Pick 3–5 angles that fit the slot and the awareness level, and write one variant for each:

| Angle | Leads with | From |
|---|---|---|
| offer | what it is and how to get it, plainly | Shapiro; Schwartz, most aware |
| outcome | the success and who they become | SB7 success and identity |
| problem | the external problem and how it feels | SB7 problem; PAS |
| difference | what the alternatives can't do | Dunford; Moore's "Unlike" |
| shift | the change that makes this matter now | Raskin; Dunford insight |
| customer | the customers' own words from `context.md` | Copyhackers voice of customer; JTBD |
| proof | the strongest verified fact or result | Copyhackers Prove It; Schwartz, product aware |

The `customer` angle needs customer words, and the `proof` angle needs a verified fact in `context.md`. Never invent a number, a name, a quote or a guarantee. Write a `[placeholder]` instead, and the owner fills it in.
