# Copywriting / messaging methodologies for a page-audit skill

Research date: 2026-12-13. Companion to the StoryBrand (SB7) research.

Legend for source quality:
- **P** = primary (originator's own site, book, talk transcript)
- **NP** = near-primary (originator quoted verbatim in an interview or transcript hosted elsewhere)
- **S** = secondary summary (blog, book review, AI summary). Treat wording as paraphrase.
- **[unverified]** = from my background knowledge, not confirmed by a source fetched in this session.

General caution: almost every source here sells something (courses, agencies, page builders, newsletters). None of these frameworks has been validated in controlled studies as a *scoring rubric*. The only quantitative evidence found is (a) Copyhackers' own A/B case studies (vendor, cherry-picked), (b) Unbounce's correlational benchmark data (vendor, observational), (c) NN/g's 2005 lower-literacy usability study (sponsored by Pfizer, n=50, task success not conversion), (d) academic reviews that find *little* support for AIDA-style sequential hierarchies.

---

## 1. Eugene Schwartz: awareness levels and market sophistication (Breakthrough Advertising, 1966)

### Sources
- Taylor Pearson book review with near-verbatim chapter extracts (S, closest to primary I could reach): https://taylorpearson.me/bookreview/breakthrough-advertising/
- Copyhackers "How to write a sales page" tutorial (P for Copyhackers' *use* of Schwartz): https://copyhackers.com/how-to-write-a-sales-page/
- Growth Method summary quoting Wiebe on awareness (S): https://growthmethod.com/stages-of-awareness/
- Stripe Atlas landing-page copy guide (S, uses awareness levels): https://stripe.com/au/atlas/guides/landing-page-copy
- Shortform summaries (S): https://www.shortform.com/blog/customer-awareness/
- I did **not** get the book text itself. It is out of print / expensive; nothing below is checked against page numbers.

### Components: five states of awareness (Schwartz orders them most aware first)
Pearson's extract, near-verbatim:
1. **Most aware** - knows the product, wants it, hasn't bought yet. "Your headline simply needs to state the name of the product and the price... Don't get fancy." (Leads with: offer, price, deal, CTA.)
2. **Product aware** - "knows of your product but doesn't want it yet." Job: "reinforce the product's superiority through visualization, documentation and mechanisms." (Leads with: differentiation, proof, mechanism, comparison.)
3. **Solution / want aware** - wants the result, doesn't know your product. "Name the desire and/or its solution in your headline." (Leads with: the desired outcome, then prove you deliver it.)
4. **Problem aware** - has a need but hasn't connected it to a solution. Same pattern as 3, but "spend a lot more time stimulating that desire." (Leads with: the problem, empathy, agitation.)
5. **Unaware** - no formula; "avoid all the angles from other states... with which the market has already been barraged." Usually lead with identification, story, or a curiosity hook, not the product.

Paraphrased rule widely attributed to Schwartz (secondary, contentkungfu review): if the prospect knows your product and that it satisfies their desire, the headline starts with the product; if they only know the desire, the headline starts with the desire; if they only feel the problem, start with the problem.

Wiebe's derivative rule (S, via Growth Method/CoSchedule): turn the awareness spectrum on its side; **page length = distance between where the visitor arrives and where they must end up**. Less aware = longer page. Copyhackers' course illustration (S): of 100 visitors, roughly 30 unaware, 30 problem aware, 30 solution aware, 7 product aware, 3 most aware.

### Components: five stages of market sophistication (how many similar claims the market has heard)
Pearson extract:
1. **First stage** (no competitors made the claim): "Be simple, be direct... State the Solution to the desire simply." e.g. "Now! Lose Ugly Fat!"
2. **Second** (competitors copied the claim): "Copy the successful claim but dramatize it" / enlarge it. e.g. "Lose up to 47 pounds in 4 weeks or receive $40 back."
3. **Third** (claims exhausted): "the emphasis shifts from what the product does to how it works" - introduce a **new mechanism**.
4. **Fourth** (competitors copied mechanisms): expand / elaborate / sharpen the mechanism ("First No-Diet Wonder Drug...").
5. **Fifth** (market disbelieves all claims): "emphasis shifts from the promise and the mechanism to identification with the prospect himself." Lead with identity / the reader's world, not promises.

The Copyhackers sales-page tutorial is a worked example: solution-aware audience, "very high" sophistication (weight loss) -> page opens with trust/authority and a "common enemy" (diets) rather than a big promise.

### Checkable on a rendered page
Awareness and sophistication are properties of the **audience/traffic**, not the page. The page can only be checked for *what it assumes*:
- Classify the hero (H1 + subhead + first CTA) by what it leads with: product/offer, differentiator/mechanism, desired outcome, problem, identity/story. This is reliably classifiable by an LLM from text.
- Compare that to a **declared** target awareness level (the skill must ask the developer: where does traffic come from? branded search / retargeting = most/product aware; generic search for a solution = solution aware; social/cold = problem/unaware).
- Mismatch heuristics: problem-first hero for branded traffic (wastes time); product-name-and-price hero for cold traffic (nothing to hook on); a bare first-stage claim ("Fast, easy invoicing") in a crowded market (stage 3+ needs a mechanism or identity).
- Page length vs. awareness: word count and number of sections before first CTA vs. declared level.
- Mechanism presence: does the page explain *how* it works (named method, unique process)? Checkable.
- Sophistication can be roughly estimated by having the agent read 3-5 competitor hero sections the developer names, and checking whether this page's main claim is one competitors also make (links to Harry Dry's "nobody else" test).

### Scoring idea
Not a quality score; a **fit** score. e.g. 0-2 "hero leads with what the declared awareness level needs", 0-2 "length / proof depth fits awareness", 0-2 "claim style fits sophistication (simple claim / enlarged claim / mechanism / identity)". Report the *inferred* level the page is written for next to the declared level.

### SB7 overlap / conflict
- **Conflict (strongest of this whole report):** SB7 prescribes one template for every page (hero = what you offer + how it improves life + how to get it; then stakes, value, guide, plan, CTA). Schwartz says the opening must change with awareness. SB7's hero most closely fits **solution/product aware** traffic. For **most aware** visitors Schwartz would cut straight to offer/price; for **unaware** or **stage-5** markets he would lead with identification/story, which SB7 pushes lower.
- **Overlap:** Schwartz's stage 5 "identification with the prospect" is close to SB7's identity transformation and "customer as hero". Stage 3/4 "mechanism" maps loosely onto SB7's **plan** (the process plan) but is stronger: it must be *unique*, not just "3 easy steps".
- SB7's "villain" is close to Copyhackers' "common enemy" device used in high-sophistication markets.
- A skill should let awareness level **re-order** SB7 sections rather than score SB7 compliance blindly.

### Evidence quality
Practitioner wisdom from a direct-response mail-order era. Hugely influential, widely adopted by CRO practitioners, but no controlled studies I could find. Its value for an audit is as a *mismatch detector*, not a score.

---

## 2. Copyhackers / Joanna Wiebe conversion copywriting

### Sources
- Review mining guide (P): https://copyhackers.com/?p=9003
- How to write a sales page, tutorial transcript (P): https://copyhackers.com/how-to-write-a-sales-page/
- Formula list "Because only rookies write from scratch" (P, Copyhackers compiling others' formulas): https://copyhackers.com/?p=12111
- 7 Sweeps, sweeps 3+4 transcript (P): https://copyhackers.com/edit-believability-sweeps-3-4/
- Zero Risk sweep (P, not fetched, title seen): https://copyhackers.com/the-zero-risk-sweep
- Voice and tone sweep (P, not fetched): https://copyhackers.com/voice-and-tone/
- Long pages / page length (P, not fetched): https://copyhackers.com/2014/07/long-pages/
- Wistia interview (NP): https://wistia.com/blog/joanna-wiebe-conversion-copywriting
- CXL VoC article citing the rehab headline (S): https://conversionxl.com/blog/voice-of-customer/

### Components
**a) Voice-of-customer (VoC) message mining** (P, ?p=9003)
- Four questions first: who is the audience; what solutions do they want; what do they use today; where are those solutions reviewed online.
- Mine reviews of *related and competing* products/books, not just yours ("It's not about your product").
- Copy exact phrases into a spreadsheet, minimal summarising. Tag: recurring questions/statements, loves, hates, worries, expectations, motivations, frustrations, excitement, feature requests.
- "Review mining data should write your copy, you shouldn't write copy." / "Instead of writing your message, steal it."
- Case: headline "If you think you need rehab, you do." (lifted from an Amazon review) vs control "Your Addiction Ends Here" -> 400%+ more clicks; 20%+ more form submits. (Vendor case study, single test.)
- Other sources: interviews, surveys asking for the emotional moment of signing up, UserTesting, analytics (sales-page tutorial: midnight visits -> "midnight craving" scene). "Sticky phrases" are pulled verbatim ("restrict, rebel, repent, repeat").

**b) Formulas Copyhackers endorses / catalogues** (P, ?p=12111) - relevant web-page ones:
- AIDA (lead-gen pages, opt-ins; "many sites skip Desire"), AIDCA (adds Conviction = proof), PAS ("tweets to long-form sales pages"), PAS + Discredit, 4Ps (two versions: Hoke "Picture, Promise, Prove, Push"; Ray Edwards "Problem, Promise, Proof, Proposal", the latter recommended for home and lead-gen pages because a painted Picture "can feel salesy"), FAB (deeper body sections where prospects know the category), PASTOR, QUEST, Star-Story-Solution, Bob Stone 7-step, value-prop formulas ("For {target} who {need}, {Name} is {category} that {benefit}"), headline formulas, CTA formulas ("I want to ___", "Get ___", RAD), testimonial formulas (4 Ss: Specific, Short, Sizzling, Signed; Before-After-Experience).
- Pre-publish checklists in the same list: **"So What? Prove It"**, **4 Cs (Clear, Concise, Compelling, Credible)**, **4 Us (Useful, Urgent, Unique, Ultra-specific)**.
- 4 Us originated with AWAI / Michael Masterson (Mark Ford) and Bill Bonner, not Copyhackers (S; attribution varies). Usual practice: rate each U 1-4.

**c) Page-structure formula (sales page tutorial, P)** - a PAS-based long-form page:
1. Headline built on pain ("meets them at their belief and their pain")
2. Trust block (credentials, logos; objection "they don't believe you" handled at top)
3. Pain story (scenario from VoC/analytics)
4. Problem + agitation (why past attempts failed)
5. Common enemy ("diets are the common enemy")
6. Solution (new approach, founder role, origin story)
7. Product (screenshots, ease, transformation timeline: first days / 30 days / months)
8. Promise ("no brainer")
9. Price drop / offer
10. Close with guarantee; best testimonial near the end
11. FAQ (from VoC questions) + final CTA
Also stated: one "big idea" the reader must be convinced of. [unverified] Copyhackers' paid "10x Sales Pages" course has a 15-point template (https://copyhackers.com/10x-sales-pages), not accessed. [unverified] Wiebe's SaaS homepage teaching commonly uses: hero (value prop), problem/pain, solution/features as benefits, proof, objection handling, CTA.

**d) Copy-review criteria: the 7 Sweeps** (editing method, from Michael Masterson's "Seven Sweeps"? [unverified attribution]; taught by Wiebe)
1. Clarity
2. Voice and tone
3. **So What** - read each line as the prospect; any block that prompts "so what?" is flagged (e.g. "Track projects from start to finish" -> what do I gain?)
4. **Prove It** - each claim needs proof: testimonials, endorsements, logos, data, screenshots, GIFs, video (e.g. "easiest way" needs "proof of ease")
5. Specificity (numbers, timeframes, examples; S)
6. Heightened emotion (help the reader visualise / feel; S)
7. Zero risk (reduce perceived risk near the CTA: guarantees, trials, privacy notes, social proof; S/P title)
After each sweep, loop back over earlier ones; finish with Clarity.

### Checkable on a rendered page
- **VoC:** not directly checkable without customer data. Checkable proxies: (1) are reviews/testimonials/support quotes available in the repo or on the site? (2) does hero/subhead language overlap with testimonial language on the page? (3) does copy use the reader's words vs internal jargon/feature names? The skill can *ask* for VoC sources and, if given, measure phrase overlap.
- **7 Sweeps** are the most audit-ready rubric found: each sweep maps to a per-block pass an LLM can do on extracted text:
  - Clarity: can a reader state what it is, who it's for, in one read? (pairs with Harry Dry's 2-second test)
  - So What: per claim, is the benefit stated or immediately implied? Flag feature-only lines.
  - Prove It: per claim, is there proof within the same section (number, testimonial, logo, screenshot, demo)? Screenshots show whether logos/screenshots/videos exist.
  - Specificity: count numbers, named entities, timeframes, concrete nouns vs abstract adjectives.
  - Heightened emotion: presence of scene/pain story/after-state imagery.
  - Zero risk: risk reducers within ~1 screen of each primary CTA (guarantee, "no credit card", cancel anytime, privacy).
- **4 Us:** score headline/subheads 1-4 each. Note "Urgent" is often inappropriate for SaaS homepages (several sources say drop it first).
- **Structure:** detect presence and order of: pain headline, trust, pain story, agitation, enemy, solution, product demo, promise, offer, guarantee, testimonials, FAQ, CTA.

### SB7 overlap / conflict
- Overlap: PAS problem/agitate = SB7 problem + stakes; "common enemy" = villain; trust block = guide's authority; empathy via VoC = guide's empathy; transformation timeline = success + identity; guarantee/zero risk partly = SB7's "plan" (agreement plan); FAQ objection handling has no clear SB7 slot.
- Conflict 1: Copyhackers says **research first, then write from customer words**; SB7 is a fill-in-the-blanks framework from the business's own understanding. A VoC-driven page may lead with the customer's raw phrasing rather than SB7's one-liner format.
- Conflict 2: Copyhackers puts **trust/authority at the top** when sophistication is high; SB7 warns against leading with yourself and keeps the guide section after stakes/value.
- Conflict 3: Copyhackers treats page structure as variable by awareness (length = awareness gap); SB7 treats it as fixed.
- Conflict 4: Copyhackers' heavy agitation (and Hoke 4Ps "Picture" of pain) can exceed SB7's guidance to touch on failure lightly ("a pinch of salt").
- The 7 Sweeps are a line-level editing pass; SB7 is a section-level message framework. They are complementary: SB7 for "is the story there", Sweeps for "is each line good".

### Evidence quality
Copyhackers publishes A/B test case studies (genuine but single tests, survivorship bias, vendor selling courses). VoC as a practice is also backed by CXL and the jobs-to-be-done community (also vendors). No independent validation of the 7 Sweeps as a rubric.

---

## 3. Harry Dry (Marketing Examples): three rules and specificity tests

### Sources
- David Perell, How I Write, "Learn Great Copywriting in 76 Minutes | Harry Dry", 2024-07-17 (NP, podcast; I did not get a transcript): https://pocketcasts.com/podcast/how-i-write/e91da6e0-23cd-013c-f63d-0acc26574db2/learn-great-copywriting-in-76-minutes-harry-dry/d8923546-5f66-48e6-b554-c25adbd3de10
- Third-party notes on that episode (S): https://tmfnk.pages.dev/see/videos/learn-copywriting-in-76-minutes-harry-dry
- Demand Curve lesson "fundamental rules of good copy" (S, examples: Volvo odometers, Heinz): https://www.demandcurve.com/lessons/fundamental-rules-of-good-copy
- Upgrow write-up (S): https://upgrow.io/blog/harry-dry-copywriting-3-rules
- Marketing Examples "17 tips for great copywriting" (P): https://marketingexamples.com/copywriting/tips
- The dedicated Marketing Examples page for the three rules returned HTTP 500; I could not read it.

### Components
Three questions to ask of any line:
1. **Can I visualise it?** Concrete image beats abstraction ("Regain fitness" -> "Couch to 5K"). [unverified, commonly cited] Dry's example: "1,000 songs in your pocket" vs "large storage".
2. **Can I falsify it?** The claim could in principle be proven true or false; vague superlatives ("best-in-class", "world's leading") can't be.
3. **Can nobody else say it?** If a competitor could put the same line on their site, it doesn't differentiate. Related rule (S): "If your competitor could've written the sentence, cut it."
Scoring, as quoted: three nos = "you've probably written a lot of rubbish"; three yeses = "you're on to something". Canonical example: New Balance "Worn by supermodels in London and dads in Ohio" [wording unverified].

Related specificity/clarity tests from Dry (P, 17 tips; S, podcast notes):
- "Write with your eraser" (every word cut from a headline is worth money); "A great sentence is a good sentence made shorter".
- "Avoid landing page words": "Unlock, unleash, enhance, exceed, empower, supercharge... Real people don't use them."
- "Kill adverbs. Kill adjectives."
- "Don't exaggerate"; "No one cares what you can do. Everyone cares what you can do for them."
- "More periods, fewer commas"; avoid passive voice; write how you talk; write scannable copy.
- "Your first line is crucial"; "Think slippery slide" (each line leads to the next); avoid "contained" titles.
- "Find the tension"; "Fence sitters don't buy"; "Stories make you memorable".
- One-Mississippi test (S): if a line takes more than ~2 seconds to understand, it's too complex.
- "Good copy reads like your customer wrote it" (S) - converges with Wiebe's VoC.
- Sales pages: bold claim, then lots of proof (S).

### Checkable on a rendered page
Best-suited of all methods to automated checks on text:
- Per headline/subhead/CTA line, LLM judges V / F / U yes-no with a one-line reason. Score 0-3 per line, report the hero line prominently.
- "Nobody else" can be made more objective by **swapping the brand name**: replace the product name with a competitor's and ask whether the line is still true/plausible; or compare against competitor hero copy if the developer supplies URLs.
- Lexical checks (deterministic, cheap): banned "landing page words" list, adverb/adjective density, superlatives without numbers, passive voice, comma-heavy sentences, sentence length.
- Falsifiability proxy: presence of numbers, named customers, timeframes, comparisons.

### SB7 overlap / conflict
- Overlap: SB7's one-liner and hero should pass these tests; SB7 itself says to be clear, not clever ("if you confuse, you lose") and to avoid jargon. Dry's tests are a quality gate on SB7's slots.
- Gap: SB7 has no explicit differentiation test; many SB7-compliant heroes ("Grow your business with less stress") fail all three Dry tests. This is the key complement.
- Mild conflict: SB7's internal/philosophical problem lines ("You deserve...", "Every family should...") are typically not falsifiable and rarely unique. Dry's tests should apply to claims and headlines, not to empathy/philosophical statements, or the audit will penalise legitimate SB7 copy.

### Evidence quality
Pure practitioner heuristics, illustrated with curated ad examples. Consistent with older advice (Ogilvy: specifics are more believable; Caples). No data. Wording of the three rules varies across secondary sources ("say it" vs "write this").

---

## 4. Classic formulas: AIDA, PAS, BAB, 4Ps, FAB

### Sources
- Copyhackers formula catalogue (P): https://copyhackers.com/?p=12111
- AIDA history and criticism (S, Wikipedia citing Strong 1925 and Vakratsas & Ambler 1999): https://en.wikipedia.org/wiki/AIDA_(marketing)
- Londero, historical-critical review of AIDA (academic, only excerpts seen): https://core.ac.uk/download/231176844.pdf
- Buffer formula list (S, includes BAB): https://buffer.com/resources/copywriting-formulas/

### Components and where each fits on a web page
| Formula | Components | Best fit on a web page | Origin / evidence |
|---|---|---|---|
| **AIDA** | Attention, Interest, Desire, Action | Whole short landing/lead-gen page: hero = A, intro/features = I, benefits + proof = D, CTA = A. Copyhackers: many pages skip Desire. AIDCA adds Conviction (proof) | E. St. Elmo Lewis, ~1898 (attribution via Strong 1925). Vakratsas & Ambler (J. Marketing 1999) review: little empirical support for a fixed sequential hierarchy of effects |
| **PAS** | Problem, Agitate, Solution | Problem-aware traffic; hero + first section, or whole long-form page (see Copyhackers structure). Also individual sections and emails | Folk origin; no primary attribution found |
| **BAB** | Before, After, Bridge | Hero/subhead pairs and transformation sections; testimonial sections; feature-to-outcome blocks. Softer than PAS | Origin unknown; one secondary source credits a copywriter as a positive alternative to PAS; [unverified] |
| **4Ps** (Hoke) | Picture, Promise, Prove, Push (user's order "Promise, Picture, Proof, Push" is a common variant) | Long sales page or hero-to-CTA arc: Picture = vivid scene, Promise = offer, Prove = testimonials/data, Push = CTA/urgency | Henry Hoke Sr. per Copyhackers; I found no primary source. Ray Edwards variant: Problem, Promise, Proof, Proposal (Copyhackers recommends this for home/lead-gen pages) |
| **FAB** | Feature, Advantage, Benefit | Feature grids/cards and body sections for product-aware readers; each card: what it is -> what it does -> what you get. Vitale form: "You get this... and it does this... so you get this" | Sales-training origin; no primary attribution found |

### Checkable on a rendered page
- Section-role tagging: an LLM labels each section (hero, problem, agitation, solution, feature, benefit, proof, offer, risk reversal, CTA). From that sequence you can detect which formula the page approximates and what is missing (e.g. AIDA with no D; PAS with no A; 4Ps with no Prove).
- FAB per feature card: does each card state a benefit, not just a feature name? (Same as the So What sweep.)
- BAB: does the page show an explicit before state and after state? Testimonials with before/after content?
- Push/Action: is there a CTA after each persuasive block, and a final one?
- **Don't score "formula compliance".** These are mutually overlapping templates; a page can't follow all of them. Use them as diagnostic lenses and as rewrite scaffolds.

### SB7 overlap / conflict
- SB7 is effectively a superset narrative arc: Problem (P of PAS), stakes (Agitate), guide + plan (Bridge / Solution), success (After), CTA (Action / Push). BAB maps cleanly onto SB7's failure -> success contrast with the plan as the bridge. 4Ps "Prove" = guide authority. FAB has no SB7 equivalent but SB7's "value proposition" section is where FAB-style bullets go.
- Conflict: AIDA/PAS/4Ps put the problem/attention first; SB7 hero puts the offer and the aspirational result first and introduces the problem after. PAS heavy agitation vs SB7's light stakes (see section 2).
- AIDA's linear model is questioned academically; SB7 is similarly unvalidated. Neither has stronger evidence than the other.

### Evidence quality
Low for all as *predictors of performance*. AIDA is the only one with academic scrutiny, and that scrutiny is mostly negative about the sequential claim. Good as structural vocabulary.

---

## 5. Plain language and readability (Ann Handley, NN/g, GOV.UK, Unbounce)

### Sources
- Ann Handley, *Everybody Writes* (2014; 2nd ed. 2022), ch. 25 "Be Rabid about Readability" and ch. 5 (front-load important words). O'Reilly page blocked (403); rules below are from search snippets of the book page (NP): https://www.oreilly.com/library/view/everybody-writes-your/9781118905616/c25.xhtml
- NN/g, Jakob Nielsen, "Lower-Literacy Users: Writing for a Broad Consumer Audience", 2005-03-13 (P): https://www.nngroup.com/articles/writing-for-lower-literacy-users/
- GOV.UK "Writing for GOV.UK" (P): https://www.gov.uk/guidance/content-design/writing-for-gov-uk
- GOV.UK blog "Sentence length: why 25 words is our limit" (2014, marked possibly out of date) (P): https://insidegovuk.blog.gov.uk/2014/08/04/sentence-length-why-25-words-is-our-limit/
- Australian Government Style Manual (P): https://stylemanual.gov.au/
- Unbounce Conversion Benchmark Report methodology (P, vendor): https://unbounce.com/conversion-benchmark-report/methodology/
- Unbounce 2024 press release (P, vendor): https://prnewswire.com/news-releases/unbounces-2024-conversion-benchmark-report-proves-that-attention-spans-are-declining-and-so-are-conversion-rates-302239407.html
- MarketingProfs on Unbounce 2017 data (S): https://www.marketingprofs.com/charts/2017/31924/lead-gen-landing-page-benchmarks-conversion-rates-and-content-metrics

### Components
- **Handley:** paragraphs no more than three sentences or six lines (one-sentence paragraphs fine); sentences no more than 25 words; put the important words at the beginning of each sentence; [unverified] varied sentence length, use of readability tools such as Hemingway, cut "weasel words". I found no Handley grade-level target. "One idea per sentence" is *not* confirmed as Handley's.
- **NN/g (2005):** aim for **grade 6 on homepage, key category and landing pages; grade 8 elsewhere**; main point at the top; single column; no moving text; linear navigation. Study: n=50, double-blind between-subjects, pharma site rewritten. Lower-literacy success 46% -> 82%, time 22.3 -> 9.5 min; **higher-literacy users also improved** (68% -> 93%, 14.3 -> 5.1 min). p<.05. Sponsored by Pfizer. Measures task success, not conversion. Note it changed layout and navigation too, not just reading level, so the effect isn't attributable to grade level alone.
- **GOV.UK:** write for a reading age of 9; plain English mandatory; 25-word sentence limit (2014 post cites research that comprehension falls as sentence length rises).
- **Australian Style Manual:** average ~15 words per sentence; max ~25.
- **Unbounce 2024 benchmark:** 41k+ landing pages, 464M visitors, July 2023-July 2024. Readability = consensus of eight formulas (Flesch-Kincaid, SMOG, Gunning Fog, etc.). Reported: pages at grade 5-7 converted at 11.1% vs 7.1% at grade 8-9 vs 5.3% at professional level; difficult words most associated with lower conversion. 2017 data: 6th-grade pages had nearly double the median conversion of university-level pages. **Observational and vendor-run**; confounded by industry, offer, traffic source, page length. Unbounce's own methodology mixes "correlate" with "direct impact".

### Checkable on a rendered page
Fully automatable on extracted visible text:
- Flesch-Kincaid grade, Flesch Reading Ease, SMOG (use several and report the consensus like Unbounce).
- Average and max sentence length; % sentences over 25 words.
- Paragraph length (sentences and rendered lines; screenshots let you count lines at mobile width).
- Front-loading: does each heading/first sentence start with the key word, not filler ("In today's fast-paced world...")?
- Complex-word ratio (3+ syllables), jargon list, passive voice.
- Main point above the fold (screenshot at mobile and desktop).
Caveat: readability formulas misfire on short marketing fragments, headlines, lists, product names and technical audiences (developer tools legitimately use longer terms). Score body copy only; exclude nav, footer, code blocks; flag rather than fail for technical B2B pages.

### Scoring idea
Bands, not pass/fail: grade <=7 good, 8-9 ok, 10+ flag (key pages); sentence average <=15-20 good, >25 flag; paragraphs >3 sentences or >6 mobile lines flag. Weight hero and CTA-adjacent copy higher.

### SB7 overlap / conflict
- Strong overlap: SB7's "clarity over cleverness", grunt test (can a caveman say what you offer, how it improves life, how to buy, in 5 seconds?), and minimal text on the hero all align. Readability metrics give SB7's clarity claims a measurable proxy.
- No real conflict. Only caution: SB7 one-liners and readability formulas both reward simplicity, but formulas can't tell whether the simple sentence says anything (pair with Dry/So What).

### Evidence quality
Best evidence in this report, still limited: NN/g is a real (small, sponsored) controlled usability study; government style guides rest on comprehension research; Unbounce is large but correlational and vendor. Handley's numbers are expert guidance without cited studies.

---

## Cross-method synthesis for the skill

- **Order of passes that avoids conflicts:** (1) Ask for audience awareness/traffic source and competitors (Schwartz). (2) Section-level narrative check (SB7, with awareness allowed to re-order sections; formula lenses AIDA/PAS/BAB/4Ps as diagnostics). (3) Line-level quality on hero, subheads, CTAs, feature cards (Dry's V/F/U, So What, Prove It, Specificity, 4 Us). (4) Readability metrics (deterministic). (5) Risk reversal near CTAs (Zero Risk).
- **Where methods disagree with SB7 and the skill must pick a rule:** hero content by awareness level; authority/trust at top vs guide later; agitation intensity; fixed vs variable page length; business-written frames vs customer-words-first.
- **Things the page alone can't tell you:** awareness level, sophistication, whether copy uses VoC. The skill must ask or accept inputs (traffic sources, competitor URLs, review/testimonial corpus).
- **Vendor bias:** Copyhackers (courses), Unbounce (page builder), Harry Dry (newsletter/courses), StoryBrand (certification), AWAI (courses). NN/g sells training too but published method and data.

## What I could not verify
- Breakthrough Advertising text itself; all Schwartz wording is from a book review and summaries.
- Harry Dry's own written statement of the three rules (marketingexamples.com rules page returned 500); podcast transcript not obtained; New Balance and iPod examples' exact wording.
- Copyhackers' full page templates (10x Sales Pages paid), their SaaS homepage template, and the detailed content of sweeps 1, 2, 5, 6, 7 (only names confirmed from primary; detail from secondary).
- Origins of BAB, FAB, and Hoke's 4Ps.
- Ann Handley's full chapter text (O'Reilly 403); no Handley grade-level target found.
- Unbounce full 2024 report (gated); grade-band numbers come from their press release / search snippets.
- Original Vakratsas & Ambler paper (seen only via Wikipedia).
