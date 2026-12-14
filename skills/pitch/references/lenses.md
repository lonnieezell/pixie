# Pitch lenses

The rubric `pitch` scores a page against. StoryBrand's SB7 framework is the backbone. The other methods fill its known gaps: positioning, proof, copy quality and fit. [methods.md](methods.md) has the sources, evidence grades and where the methods conflict.

Rate every check `pass`, `partial`, `fail` or `na`. `na` is allowed only where the **N/A ok** column says `yes`, and only for the reason given in **N/A when**. A lens score is `round(10 × (passes + ½ × partials) / checks rated)`. The script works it out, so never write a lens score yourself. If every check in a lens is `na`, the lens isn't scored.

**The grunt test passes** only when `first.offer`, `first.better` and `first.how` all pass, judged at both widths.

## Context decides conflicts

Read `context.md` before you rate anything. These rules settle where the methods disagree:

- **The awareness level decides what the first screen leads with.** It doesn't decide whether the first screen is clear.

  | Visitors are | The first screen leads with |
  |---|---|
  | most aware (branded search, retargeting, existing customers) | the offer, the price, the action |
  | product aware | proof and how it works |
  | solution aware (searching for this kind of product) | the outcome they want |
  | problem aware (cold, social) | the problem, then the outcome |
  | unaware | identification, a story, or a hook |

  SB7's standard header fits solution- and product-aware visitors. Never fail `first.*` checks because the page leads with the problem for problem-aware traffic.
- **The header states the offer, and the subheader can carry the transformation.** An aspirational one-liner with no offer fails `first.offer`.
- **Stakes are a pinch of salt.** One short block, true to the customer's situation. Heavy agitation or invented fear is `partial` on `story.stakes`.
- **Customer words beat template copy.** When `context.md` lists customer words, copy that uses them beats copy that follows a formula.
- **B2B with a buying group:** a role or product page tells one hero's story. The homepage carries the shared message (category, differentiation, why now) and routes visitors to those pages. Don't fail a homepage for not telling each role's full story.
- **Empathy and philosophical lines aren't claims.** Harry Dry's tests (`copy.visualize`, `copy.falsify`, `copy.only-us`) apply to headlines and claims, not to "Nobody should have to…" lines.
- **Unknown context means `na`, never a guess.** If `context.md` doesn't give the awareness level or traffic source, the `fit.*` checks that need it are `na`. Say so in the evidence.

## Lens 1: First impression (`first`)

Judge from the first-screen screenshots (`fold-390`, `fold-1280`), the way a visitor sees the page in its first 5–10 seconds.

| ID | Check | Sources | N/A ok |
|---|---|---|---|
| `first.offer` | Within the first screen, a stranger can say what is offered: the product or service and its kind, in plain words. A slogan alone fails. | SB7 grunt test; MECLABS "where am I"; Shapiro | no |
| `first.better` | The first screen says how it makes the customer's life better: an outcome, not a feature list. | SB7 grunt test; LIFT value | no |
| `first.how` | The first screen shows how to get it: a direct call to action is visible at both widths, and its label says what happens. | SB7 grunt test; NN/g fold attention | no |
| `first.headline` | The headline has about 12 words or fewer, puts its meaning in the first words, and reads as a statement, not a riddle. | NN/g layer-cake; Shapiro | no |
| `first.imagery` | Images show the product in use or the customer's success, not abstract stock or decoration. Pass when no image is used and the text carries the first screen alone. | SB7 images of success; Shapiro | no |
| `first.flow` | Nothing covers the offer (a pop-up, a cookie wall, a chat bubble over the CTA), and something visibly continues below the fold, so there's no false floor. | NN/g; LIFT distraction | no |
| `first.mobile` | At the narrowest width, the offer and the CTA are still in the first screen and aren't pushed down by an image, the nav or a banner. | NN/g | no |

## Lens 2: Story (`story`)

The SB7 elements, plus Raskin's "why now". Judge from the whole page.

| ID | Check | Sources | N/A ok |
|---|---|---|---|
| `story.character` | One specific customer, and what they want, is clear. The page is about them ("you"), not the company ("we"). | SB7 character | no |
| `story.problem` | The external problem is named concretely: the tangible thing in the way. | SB7 problem; JTBD push | no |
| `story.internal` | The internal problem, how it feels to the customer, is acknowledged. | SB7 internal problem | no |
| `story.villain` | One root cause is named, real and relatable (SB7's villain, Raskin's "old way"). It isn't a person or a competitor's name. | SB7 villain; Raskin; Copyhackers common enemy | no |
| `story.guide` | The brand shows empathy ("we understand…") and authority (testimonials, numbers, awards, logos) together, as the guide, not the hero. | SB7 guide | no |
| `story.plan` | A plan the visitor can follow: about 3 numbered steps to buy or start (the process plan), or a promise that removes a fear (the agreement plan). | SB7 plan | no |
| `story.stakes` | The cost of doing nothing is shown, briefly and honestly. | SB7 failure; LIFT urgency | no |
| `story.success` | A concrete picture of life after: what they have, feel and can do. | SB7 success; Raskin promised land; JTBD pull | no |
| `story.transformation` | Who the customer becomes is implied (from → to). | SB7 identity transformation | yes, when the context says the buyer is a technical evaluator buying a tool, where identity copy would read as fluff |
| `story.why-now` | A change in the world or the market makes this matter now, and it's specific, not "AI is changing everything". | Raskin shift; Dunford insight | yes, when the context says the product isn't new to the market and the visitors are most aware |
| `story.one-liner` | Near the top, the page states or clearly implies a one-liner: problem, then solution, then result. | SB7 one-liner | no |

## Lens 3: Positioning (`position`)

Can the Moore statement be filled in from the page alone: *For [target] who [need], [product] is a [category] that [benefit]. Unlike [alternative], it [differentiator].* Fill those slots in the reply's `positioning`.

| ID | Check | Sources | N/A ok |
|---|---|---|---|
| `position.category` | The market category is named in words a buyer would search for, in or near the first screen. A trend word alone ("AI-powered") fails. | Dunford; Moore | no |
| `position.best-fit` | It says who it's for, specifically. "For everyone" or "teams of all sizes" fails. | Dunford best-fit customer; Moore target | no |
| `position.alternative` | It acknowledges what buyers do today: the status quo, doing nothing, a competitor type, hiring someone. | Dunford alternatives; JTBD habit; Raskin old game | no |
| `position.differentiator` | At least one key claim passes the swap test: put a likely competitor's name in, and the claim stops being true. | Dunford; Wynter differentiation; MECLABS exclusivity | no |
| `position.value-link` | Each differentiator or feature is tied to a "so that" outcome the buyer cares about. No orphan features. | Dunford value; Value Proposition Canvas; FAB | no |

## Lens 4: Proof and risk (`proof`)

| ID | Check | Sources | N/A ok |
|---|---|---|---|
| `proof.near-claims` | The main claims have proof in the same section: a number, a named testimonial, a logo, a screenshot or a demo. | Copyhackers Prove It; MECLABS credibility | no |
| `proof.testimonials` | Testimonials are specific and attributed (name, role or company, a photo where it fits), and say what changed. | Copyhackers 4 Ss; BAB | yes, when the context says the product is pre-launch with no customers yet |
| `proof.best-fit` | The proof comes from customers who look like the target customer. | Dunford proof; Raskin evidence | yes, under the same pre-launch condition as `proof.testimonials` |
| `proof.risk-near-cta` | A risk reducer sits within one screen of the primary CTA: a guarantee, a trial, "no card needed", cancel anytime, or a privacy note by the form. | JTBD anxiety; Copyhackers Zero Risk; MECLABS anxiety | no |
| `proof.objections` | The main objections are answered on the page: price, how long it takes, security, "will it work for me". | Dunford objections; Shapiro | no |
| `proof.switching` | Switching is made easy: import from what they use now, "works with", migration help, a low-commitment first step. | JTBD habit | yes, when the context says there is no incumbent tool or service to switch from |
| `proof.honest-urgency` | There's no fake urgency or scarcity, such as a countdown that resets or "only 2 left" with no source. Pass when there's no urgency at all. | LIFT urgency; ethics | no |

## Lens 5: Copy (`copy`)

Line-level quality. Use `checks.json` for the numbers: reading grade, sentence length and filler words.

| ID | Check | Sources | N/A ok |
|---|---|---|---|
| `copy.visualize` | The headlines and key claims are concrete enough to picture. | Harry Dry rule 1 | no |
| `copy.falsify` | The key claims could be proven true or false: numbers, timeframes, named things. Superlatives with nothing behind them fail. | Harry Dry rule 2; Copyhackers specificity | no |
| `copy.only-us` | The headlines and subheads couldn't sit on a competitor's site unchanged. | Harry Dry rule 3 | no |
| `copy.so-what` | Every feature line states, or clearly implies, what the reader gains. | Copyhackers So What; FAB | no |
| `copy.plain` | Body copy is at about reading grade 7 or below, sentences average 20 words or fewer, and `checks.json` lists few or no filler words. The grade target loosens to 9 when the context says the audience is technical or financial. | Unbounce benchmark; NN/g; GOV.UK; Handley | no |
| `copy.scannable` | Sections are led by headings that put their informative words first, use lists where there are lists, and have no walls of text. | NN/g layer-cake and F-pattern | no |
| `copy.customer-words` | The copy uses the customers' own words from `context.md`, for their problem and the outcome they want. | Copyhackers voice of customer; JTBD | yes, when `context.md` lists no customer words |
| `copy.you` | It talks to the reader more than about the company. | SB7; Harry Dry | no |

## Lens 6: Focus and friction (`focus`)

Use `checks.json` → `ctas`, `first_screen` and `forms`.

| ID | Check | Sources | N/A ok |
|---|---|---|---|
| `focus.one-action` | There is one direct CTA, and it uses the same label everywhere: the nav, the first screen, after the plan, and at the end. | SB7 direct CTA; Shapiro; LIFT clarity | no |
| `focus.cta-label` | CTA labels say what happens ("Start a free trial", "Book a call"), not "Submit", "Learn more" or "Click here". | NN/g; LIFT clarity | no |
| `focus.repeat` | The direct CTA comes again after the key sections and at the end of the page. | SB7 | no |
| `focus.transitional` | A transitional CTA (a free guide, checklist, tool or trial) gives visitors who aren't ready another way in, and it looks secondary to the direct CTA. | SB7 transitional CTA; LIFT distraction | yes, when the context says the page's goal is a single action and visitors are most aware |
| `focus.distraction` | Few competing actions or exit links sit in the first screen or near the CTAs, and nothing autoplays or rotates. | LIFT distraction; MECLABS friction | no |
| `focus.form` | Forms ask only for what the next step needs. Count the fields and required fields in `checks.json`. | MECLABS friction | yes, when the page has no form |
| `focus.length` | The page's length fits the awareness level (less aware visitors need a longer page), and each section is short. | Schwartz via Copyhackers; Unbounce word count | yes, when `context.md` gives no awareness level |

## Lens 7: Fit (`fit`)

Fit to the audience and traffic in `context.md`. It isn't quality in general.

| ID | Check | Sources | N/A ok |
|---|---|---|---|
| `fit.awareness` | The first screen leads with what the declared awareness level needs (the table above). Name the level the page is written for in the reply's `awareness`. | Schwartz | yes, when `context.md` gives no awareness level |
| `fit.sophistication` | In a crowded market, the main claim offers a mechanism (how it works differently) or identification, not a bare claim every competitor makes. | Schwartz market sophistication | yes, when `context.md` names no competitors |
| `fit.traffic` | The first screen matches what the traffic source promised: the ad, the search term, the email. | LIFT relevance; MECLABS motivation | yes, when `context.md` gives no traffic source |
| `fit.roles` | B2B: the page serves the buying role it's meant for, and a buyer can answer price, security and integration questions without talking to sales. | Gartner buying groups; Dunford | yes, when the context says B2C or a single buyer |
| `fit.goal` | The primary CTA is the page's declared goal in `context.md`. | MECLABS; LIFT | yes, when `context.md` gives no goal for this page |

## Site checks (`site`)

Only in a whole-site run. They're rated once for the site, from every page's first screen and text plus the key pages' BrandScripts. They aren't part of any page's lens scores. The report scores them as a separate `site` lens with the same formula.

| ID | Check | Sources | N/A ok |
|---|---|---|---|
| `site.message` | The key pages tell one story: the same category, the same core promise, a compatible one-liner. | SB7 brand script; Gartner consistent value | no |
| `site.cta` | The direct CTA uses the same label across pages, unless a page's goal is different. | SB7 | no |
| `site.claims` | No two pages contradict each other on numbers, prices, guarantees or who it's for. | Gartner consistent value | no |
| `site.scripts` | Each product or role page's story fits the brand's story: the same guide, a compatible villain, the same plan style. | SB7 brand, division and product scripts | yes, when there is only one product and no role pages |
| `site.roles` | B2B: every buying role has a page or section that answers its main question. The pages cover the buying jobs: problem, solution exploration, requirements, supplier selection, validation and consensus (for example, something a buyer can share with their team). | Gartner buying jobs | yes, when the context says B2C or a single buyer |
| `site.routing` | The homepage carries the shared message and routes each kind of visitor to its page. | Gartner; Raskin | no |
| `site.self-serve` | Price, security and integration answers can be found without talking to sales. | Gartner rep-free buying | yes, when the context says B2C, or that one person both chooses and buys |

## Severity

| Level | Meaning |
|---|---|
| S1 | Breaks the grunt test or the page's main conversion: no clear offer in the first screen, no CTA, a CTA that goes nowhere, or a claim that could be false. |
| S2 | A missing story element or positioning slot that the page's goal needs, or no proof for the main claim. |
| S3 | Weak execution: a vague headline, filler, inconsistent CTA labels, an orphan feature. |
| S4 | Polish. |

## Rewrite slots

A finding that needs new copy names the slot it belongs in. A slot ending in `headline`, `subhead` or `cta` has a word limit of 12, 30 or 5 words. Common slots:

`hero.headline`, `hero.subhead`, `hero.cta`, `section.stakes`, `section.value`, `section.guide`, `section.plan`, `section.success`, `section.transitional`, `section.explanatory`, `section.faq`, `section.NAME.headline` for a section's own heading, `nav.cta`.

The lenses that judge each slot. A slot that fits two rows takes the first row it fits, so `hero.cta` is judged as a CTA:

| Slot | Lenses |
|---|---|
| `*.cta` | first, focus, copy |
| `hero.*` | first, story, position, copy, fit |
| `section.stakes`, `section.success`, `section.plan`, `section.guide` | story, proof, copy |
| `section.value`, `section.explanatory` | position, proof, copy |
| `section.transitional`, `section.faq` | focus, proof, copy |
