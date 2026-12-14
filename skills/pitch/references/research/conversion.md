# Conversion-optimisation heuristics: research notes

Researched 2026-12-13 for a Claude Code skill that audits, scores and reworks marketing pages. StoryBrand (SB7) was researched separately. Each source is marked **[primary]** (the originator's own site or paper), **[near-primary]** (the originator's company or a licensed partner) or **[secondary]** (a third-party summary).

Evidence grades:
- **A**: peer-reviewed or large observational dataset with stated method.
- **B**: vendor A/B tests or vendor dataset with some numbers, not independently replicated.
- **C**: practitioner framework or opinion, with no published validation.

---

## 1. MECLABS Conversion Sequence Heuristic

### Formula and terms
`C = 4m + 3v + 2(i − f) − 2a`

| Term | MECLABS definition (quoted where possible) |
|---|---|
| C | "Probability of conversion" |
| m | "Motivation of user" (the customer). This is the biggest lever, but it is mostly set by *who arrives* (traffic source, intent), not by the page. |
| v | "Clarity of the value proposition (why)" (2010 whitepaper). The 2014 blog post calls it the "force of your value proposition". |
| i | "Incentive to take action". It is meant only to "tip the balance" against friction. It is paired with f so that it can't stand in for value. |
| f | "Friction elements of process", or "psychological resistance". MECLABS courses split friction into length (number of fields or steps) and difficulty (how hard each one is). The split is from memory, not verified this session. |
| a | "Anxiety about entering information". The 2014 post defines it as "a psychological concern the prospect has about the offer, which may not be conscious". Examples: credit-card safety, post-purchase regret, finding a cheaper price elsewhere. |

- **The numbers are weights, not a calculation.** MECLABS says repeatedly that this is "a heuristic, not an equation" and a "thinking tool". The coefficients show *relative importance*: m > v > (i, f, a).
- **No derivation is published.** MECLABS claims the tool was distilled from "more than 10,000 sales paths over the past 20 years" (2017). Other pages say 20,000. Neither shows how the weights were derived.

### Value-proposition sub-heuristic (MECLABS / MarketingSherpa)
- The force of a value proposition rests on four "cognitive conclusions", grouped in two dyads:
  - **Appeal** ("I want it") and **Exclusivity** ("I can't get it anywhere else").
  - **Clarity** ("I understand it") and **Credibility** ("I believe it").
- MECLABS also frames value as net force: the force of value minus the force of cost, where cost is material plus mental.
- MarketingSherpa says marketers "struggle the most with credibility".

### The "first seven seconds" claim: *Clarity Trumps Persuasion* (MarketingExperiments whitepaper, about 2010)
- A visitor must answer three questions within about 7 seconds: **1. Where am I? 2. What can I do here? 3. Why should I do it?**
- Example test: a home-page clarity redesign took visit-to-lead conversion from 4.86% to 14.65%, a "201%" gain. Two other treatments gained 175% and 170%.
- Sample sizes and significance are not visible in the extracted text.
- Other lessons from the whitepaper:
  - Low-contrast headlines, or headlines inside banner-like boxes, get mistaken for ads.
  - "Specificity in copy and credibility indicators reduce anxiety."
  - A form that implies a sales call creates anxiety.

### What a screenshot or text check can see
- **m (motivation):** mostly not observable. A proxy is whether the headline speaks to the intent implied by the traffic source. That needs the ad, query or referrer, which the skill would have to ask for.
- **v (value proposition):**
  - Headline and subhead state a specific benefit.
  - An exclusivity claim, meaning why us rather than alternatives.
  - Credibility evidence next to the claims: numbers, logos, testimonials.
  - The "Where am I / What can I do / Why" questions are answered in the first screenful.
- **i (incentive):** is there a free trial, bonus, discount or guarantee? Is it secondary to the value proposition rather than leading?
- **f (friction):**
  - Count form fields and steps.
  - Mandatory fields that aren't needed.
  - Number of decisions before the CTA.
  - Visual clutter and copy length.
- **a (anxiety):**
  - Privacy note at the email or card field.
  - Security marks, guarantee and refund wording, pricing transparency.
  - No implied sales call.
  - Practitioners use "proximity": put the anxiety-reducer right next to the point where the anxiety arises. This is MECLABS course language, recalled rather than verified this session.

### How practitioners score it
- There is no official numeric rubric.
- The MECLABS web clinics walk a page term by term and mark each one weak, OK or strong, with annotated screenshots.
- A skill could use a 1–5 rating per term weighted 4/3/2/2/2 as an *ordering device*. It should say clearly that the result is not a probability.

### Overlap and conflict with SB7
- **Overlap:**
  - v-clarity matches the grunt test (what do you offer, how will it improve my life, how do I get it). "Where am I / What can I do / Why" maps almost one to one.
  - Credibility matches the guide's *authority*.
  - Friction matches the simple 3-step plan.
  - Anxiety matches the "agreement" / risk-reversal elements and the failure-avoidance framing.
- **Differences:**
  - MECLABS weights *motivation* (a traffic and audience fact) above everything. SB7 treats the customer's problem as something copy *surfaces*, not something it is weighted by. A skill should flag when a page can't be judged without knowing traffic intent.
  - MECLABS says *clarity beats persuasion*, which is compatible with SB7.
  - MECLABS puts incentives explicitly last. SB7 is silent on incentives.
  - Exclusivity (differentiation) is explicit in MECLABS. SB7 positions the brand as guide and differentiates only implicitly.

### Evidence quality
**B/C.** The firm's own test library is not public. Lifts are reported as case studies, usually without sample size or confidence intervals. The coefficients are expert judgment.

**Vendor bias:** MECLABS sells training, certification and consulting.

### Sources
- https://marketingexperiments.com/value-proposition/customer-anxiety-conversion-heuristic (2014, formula and definitions) [near-primary]
- https://marketingexperiments.com/conversion-marketing/the-meclabs-conversion-heuristic-applied (2017, "10,000 sales paths", "thinking tool") [near-primary]
- http://marketingexperiments.com/images/multifiles/whitepapers/MEx-Clarity-Trumps-Persuasion.pdf (definitions, 3 questions, 201% test) [near-primary]
- https://marketingexperiments.com/journals/4th%20Quarter%20(2010)%20-%20MEx%20Research%20Journal.pdf (too large to fetch; a search snippet quoted "tip the balance" and "psychological resistance") [near-primary]
- https://marketingsherpa.com/article/how-to/value-proposition-assessment-framework (appeal, exclusivity, clarity, credibility) [near-primary]
- https://cxl.com/blog/value-outweigh-cost/ (MECLABS guest post on value force minus cost force) [near-primary]

---

## 2. WiderFunnel LIFT Model (Chris Goward, 2009; now Conversion.com)

### Components and the original diagnostic questions
| Factor | Role | Question (from Conversion.com) |
|---|---|---|
| Value Proposition | the core "vehicle". A cost-vs-benefit equation that sets conversion *potential* | (none given; the book treats it as the foundation) |
| Relevance | driver | "Does your web page relate to what your visitor thought they were going to see?" This covers source and message match. |
| Clarity | driver | "Does your web page clearly articulate your value proposition and call-to-action?" This covers design *and* copy clarity. |
| Urgency | driver | "Is there any indication on your web page that an action should be taken now?" Urgency has an internal part (the visitor's existing state) and an external part (offer, deadline, tone). |
| Anxiety | inhibitor | "What are the potential misgivings your visitor might have about taking the conversion action?" This covers credibility and trust. |
| Distraction | inhibitor | "Are there elements on your page that could divert your visitor away from the goal?" |

- **Diagram:** the value proposition is drawn as an airplane, the drivers as lift, and the inhibitors as drag. This is from memory of Goward's diagram. The current Conversion.com page doesn't mention it.
- **Further reading:** Goward's book *You Should Test That!* (Wiley, 2013) covers the model in depth. The page says the model includes "27 and counting" sub-factors and tips. I could not list them.

### What a screenshot or text check can see
- **Relevance:**
  - Headline matches the ad, query or referrer copy.
  - The page's audience matches the stated target.
  - Imagery fits the visitor's context.
  - Needs the traffic source as input, otherwise check only internal consistency.
- **Clarity:**
  - One primary message in the hero.
  - Visual hierarchy guides the eye to the CTA.
  - CTA label says what happens.
  - Plain language.
- **Urgency:**
  - A *legitimate* time or quantity reason, or a cost-of-delay framing.
  - Flag fake timers and fake scarcity as anxiety-raising and an ethics risk.
- **Anxiety:**
  - Trust signals, guarantees, privacy, pricing visibility.
  - Contact details, reviews.
  - Professional design. Fogg's prominence-interpretation theory says prominent sloppy elements cut credibility.
- **Distraction:**
  - Count competing CTAs and exit links (global nav on a campaign page).
  - Auto-rotating carousels, pop-ups, visual noise.
  - Unbounce calls the CTA-to-link ratio "attention ratio". Not verified this session.

### How it scores
- Qualitative. It is used in "LIFT analysis" workshops: annotate a screenshot with + (driver) and − (inhibitor) points, then turn each point into a hypothesis.
- No numeric scale is published.

### Overlap and conflict with SB7
- **Overlap:**
  - The value proposition at the core matches the SB7 one-liner and the "what will my life look like" outcome.
  - Clarity matches the grunt test.
  - Anxiety matches the guide's authority (testimonials, stats, logos).
  - Distraction matches SB7's "don't make me burn calories" (one direct CTA, repeated).
- **Conflicts and tension:**
  - LIFT's *Urgency* overlaps with SB7 *stakes/failure*. But SB7 builds urgency from the cost of the unsolved problem, not from offers or deadlines. Treat SB7 stakes as the internal-urgency lever.
  - Distraction pushes for *removing* nav and secondary links. SB7's *transitional CTA* (lead magnet) is technically a second option. Reconcile: one direct CTA as the primary, the transitional CTA visually secondary, and no unrelated exits.
  - Relevance (message match with the traffic source) has no SB7 counterpart. SB7 assumes a single brand script, while LIFT is per-campaign.

### Evidence quality
**C.** The model is a framework from consulting experience. The page cites a testimonial, not test data. Individual WiderFunnel case studies exist (B), but they don't validate the model itself.

**Vendor bias:** an agency methodology used to sell engagements.

### Sources
- https://conversion.com/?p=4613 (The LIFT Model, Conversion.com, formerly WiderFunnel) [primary]
- https://www.oreilly.com/library/view/you-should-test/9781118463833/c05.html (Goward, *You Should Test That!*, ch. 5) [primary, not read in full]
- https://umbrex.com/resources/frameworks/marketing-frameworks/lift-model-for-conversion-value-relevance-clarity-anxiety-distraction-urgency/ [secondary]

---

## 3. CXL / Peep Laja: ResearchXL, PXL, and Wynter message testing

The cxl.com blog returned HTTP 403 to automated fetches. The PXL and ResearchXL details below come from a licensed partner and from secondary pages that cite the CXL originals.

### 3a. ResearchXL (CXL; now run by Speero, the agency Laja founded)
- **Steps** (Speero's current version):
  1. UX heuristic analysis
  2. Technical and analytics analysis (configuration audit, then data analysis)
  3. Mouse-tracking analysis (heatmaps, scroll maps, recordings)
  4. On-site polls
  5. Customer surveys
  6. User testing
  7. Copy testing
  8. Collating insights and taking action
- **CXL's original list** has 6 steps: technical, heuristic, web analytics, mouse tracking, qualitative surveys, user testing. Copy testing was added later.
- **Heuristic review criteria:**
  - **Relevance:** "Does the page meet the user's requirements? Does it answer their questions?"
  - **Clarity:** "Does the site clearly communicate everything the user needs to know?"
  - **Value:** "How does your customer benefit from landing on this page?"
  - **Friction:** "Is anything causing doubt or uncertainty? How can this be simplified?"
  - **Distraction:** "Does anything detract away from the action you want your customers to take?"
  - Speero's newer Heuristics Blueprint has 60 guidelines in 5 themes and replaces *Distraction* with *Motivation*.
- **Output buckets:**
  - **Test:** could lift conversions.
  - **Instrument:** fix the analytics first.
  - **Hypothesize:** no clear fix yet.
  - **Just Do It:** an obvious fix that needs no test.
  - **Investigate:** needs more digging.
- **Severity:** CXL's original post rated each issue 1–5 stars. This is from memory; the blocked cxl.com page couldn't confirm it.

#### Observable on a rendered page
The heuristic step only. The other steps need analytics, recordings or users.

The bucket idea is directly useful for the skill. "Just Do It" covers fixes that are clearly broken, such as an unreadable CTA or a missing value proposition. "Test" covers changes that should be A/B tested.

### 3b. PXL prioritisation (CXL)
Binary scoring, maximum 14 points:

| Question | Points |
|---|---|
| Is the change above the fold? | 1 / 0 |
| Is it noticeable within 5 seconds? | 2 / 0 |
| Does it add or remove an element? | 2 / 0 |
| Is it designed to increase user motivation? | 1 / 0 |
| Does it run on high-traffic pages? | 1 / 0 |
| Does it address an issue found in user testing? | 1 / 0 |
| …found in surveys, polls or interviews? | 1 / 0 |
| …found in digital analytics? | 1 / 0 |
| Is it supported by heatmaps, mouse tracking or eye tracking? | 1 / 0 |
| Ease of implementation | 3 (<4 h), 2 (≤8 h), 1 (<2 days), 0 (>2 days) |

- **Why binary:** Laja argued that ICE and PIE 1–10 scores are subjective. Binary questions force objectivity and reward ideas backed by evidence and big visible changes.
- **Use for the skill:**
  - PXL ranks *test ideas*, not pages.
  - The skill can use it to rank its *recommendations*. Above the fold, noticeable in 5 seconds and add/remove element are all checkable from screenshots.
  - The evidence questions will usually score 0 unless the developer supplies data.
  - Ease of implementation can be estimated from the code.

### 3c. Wynter message testing (Laja, B2B)
- **Dimensions** (Wynter's definitions):
  - **Clarity:** "How well you communicate your offer to your customers and how well they understand it."
  - **Relevance:** "How your value proposition aligns with customers' needs."
  - **Value:** "How important, timely, and beneficial your message is for your users."
  - **Differentiation:** "Why your offer is different from the rest."
  - Laja's talks and posts add **Friction / Objections** as a fifth dimension. The Wynter guide doesn't name it.
- **Method:**
  - A panel of target buyers, recruited by job title, seniority, company size and industry, from a "90,000+ identity-verified B2B professionals" panel.
  - Buyers read the page section by section and give open-ended reactions. A third-party summary describes 1–5 Likert ratings per dimension. The Wynter guide stresses qualitative themes instead.
  - Sample of about 12–20 per segment, justified by qualitative saturation.
  - Run *before* launch, unlike A/B tests.
- **Message-market fit** (secondhand, from Laja interviews): messaging that convinces the target audience your product is the best choice for their jobs-to-be-done. A product can have product-market fit and still fail on messaging.
- **AI grader:** Wynter now runs an AI grader at grader.wynter.com that uses *AI-simulated buyer personas*. It shows that simulated buyer panels are a commercial pattern. Its scores are directional only.

#### Observable on a rendered page
- **Clarity:** can a reader say what it is and who it's for after the hero?
- **Relevance:** does the page name the buyer's role or situation and their problem?
- **Value:** are outcomes specific and quantified?
- **Differentiation:** is there an explicit "unlike X" or a unique mechanism, or only category claims any competitor could make? A skill can run a swap test: replace the brand name with a competitor's and see if the copy still holds.

#### Overlap and conflict with SB7
- **Overlap:**
  - Clarity matches the grunt test.
  - Relevance matches *character + problem*, meaning the customer names themselves in the copy.
  - Value matches *success*.
- **Gap:** differentiation is the biggest gap in SB7. SB7 says position yourself as the guide, not the hero, but doesn't demand a reason to choose this guide over others. Wynter and MECLABS exclusivity fill that gap.
- **Tension:**
  - Wynter assumes B2B buyers are skeptical and want specifics, proof and pricing. SB7's emotional "internal problem" and "philosophical problem" copy can read as fluff to B2B panels.
  - This is Laja's frequent criticism of "vague" copy. It is not a measured result.

### Evidence quality
- ResearchXL and PXL: **C** (process frameworks).
- Wynter: **C/B** (vendor case studies such as PandaDoc and Loom). The sample-size logic is borrowed from qualitative research.

**Vendor bias:** Wynter sells message testing, so "test messaging before A/B testing" is its pitch. CXL sells training and Speero sells research.

### Sources
- https://cxl.com/blog/better-way-prioritize-ab-tests/ (PXL original; 403) [primary, not fetched]
- https://www.growthmethod.com/pxl-framework/ (full PXL table and point brackets) [secondary]
- https://cxl.com/blog/how-to-come-up-with-more-winning-tests-using-data/ (ResearchXL original; 403) [primary, not fetched]
- https://speero.com/post/how-to-create-winning-tests-using-the-researchxl-model (steps, heuristic questions, buckets) [near-primary]
- https://speero.com/blueprints/heuristics-blueprint (60 guidelines; Motivation variant) [near-primary]
- https://wynter.com/post/message-testing (2025, definitions, panel, sample size) [primary]
- https://wynter.com/use-cases/get-to-message-market-fit [primary]
- https://earlynode-wordpress.vercel.app/newsletters/achieving-message-market-fit-with-peep-laja-founder-wynter (message-market fit definition) [secondary]

---

## 4. Nielsen Norman Group: how people read web pages

| Finding | Numbers | Study | Grade |
|---|---|---|---|
| **People leave within 10–20 seconds** | Probability of leaving is highest in the first seconds. "The first 10 seconds… are critical." After about 30 seconds the leave rate flattens, and people who stay often stay 2+ minutes. Average visit is a little under 1 minute. 99% of pages show "negative aging" (the longer someone stays, the less likely they are to leave). | Liu, White & Dumais, "Understanding web browsing behaviors through Weibull analysis of dwell time", SIGIR 2010 (Microsoft Research). 205,873 pages, each with >10,000 visits, >2 billion dwell times, from browser-plugin logs. Nielsen's write-up: 11 Sep 2011. | **A** (peer-reviewed, huge log dataset; it measures leaving, not *why*) |
| **People read about 20% of the words** | At most 28% of the words on an average 593-word page, 20% more likely. Visit time ≈ 25 s + 4.4 s per 100 words, so each added 100 words gets about 18% read. Half the text is read only on pages of ≤111 words. | Weinreich, Obendorf, Herder & Mayer, "Not Quite the Average", ACM TWeb 2(1), 2008. 25 users, 59,573 page views (45,237 after cleaning), collected 2005. NN/g article: 5 May 2008. | **A−** (peer-reviewed; small, highly literate sample; reading time inferred, not eyetracked) |
| **Most people scan** | 79% scanned, 16% read word by word. Concise + scannable + objective writing was 124% more usable; concise alone (about half the words) 58%; scannable 47%; objective (non-promotional) 27%. | Nielsen, "How Users Read on the Web", 1997. Five versions of the same site, tasks measured. Sample size not given. | **B** (old, small, but replicated in spirit) |
| **F-pattern** | Two horizontal sweeps, then a vertical scan down the left. Happens when text is unformatted, the user wants to be efficient, and the user isn't committed. "The default pattern when there are no strong cues." Mirrored for right-to-left languages, and seen on mobile. | Eyetracking, 2006: 232 users, "thousands" of pages. Re-run 2017 (Pernice), e.g. 47 participants on one page. | **A−** (large eyetracking program; qualitative pattern, not a rate) |
| **Other scanning patterns** | Layer-cake: fixations on headings and subheadings, "by far the most effective way to scan". Spotted: hunting for a link, number or word. Marking: eyes fixed while scrolling (mobile). Bypassing: skipping repeated first words of list items. Commitment: reads everything, "don't count on it". | NN/g eyetracking. Layer-cake first documented 2004. Article 4 Aug 2019 (e.g. a heatmap from 9 participants). | B |
| **Above-the-fold share of attention** | 2018: **57%** of viewing time in the first screenful, ~17% in the second (74% total), 81% through the third. 2010: **80%** above the fold. Top 20% of page height gets >42% of viewing time; top 40% gets >65%. | Fessenden, "Scrolling and Attention", 15 Apr 2018. 120 participants, >130,000 fixations, 1920×1080. (2010 study used 1024×768.) | **A−** |
| **50-ms aesthetic judgment** | Aesthetic impression forms in about 50 ms and rarely changes. Prominent elements dominate credibility judgments (Fogg). More than 4 colors or 2 fonts risks overload. | Lindgaard et al. 2006 (Behaviour & IT), cited in NN/g, 1 Oct 2017. | A (the underlying paper); the color and font limits are NN/g opinion (C) |

### NN/g recommendations a checker can test on screenshots and text
1. The value proposition is understandable within 10 seconds: in the hero, plain words.
2. The most important info is in the first two paragraphs, or the first screenful.
3. Headings and subheadings stand out visually *and* front-load their most informative words. Layer-cake readers read only the first few words.
4. Each subheading describes all of its section, and only its section.
5. Bold key phrases. Use bullets and numbered lists for lists and processes.
6. Descriptive link and CTA text, never "click here".
7. Cut words. Fewer words means a higher share gets read.
8. Avoid **false floors**. Something should visibly continue past the fold.
9. Primary CTA above the fold, repeated lower down.
10. Mobile: the same principles, with even less above the fold.

Possible automated proxies:
- Word count per section.
- Heading density.
- First-3-words informativeness of each heading.
- CTA position at 1440×900 and 390×844 viewports.
- Whether the hero headline is under ~10–12 words.

### Overlap and conflict with SB7
- **Strong support:**
  - The 10-second leave decision is the empirical basis for SB7's grunt test.
  - The above-the-fold attention share supports SB7's "header must say what you offer, how it improves my life, how to get it, with a CTA".
  - The 20% reading rate supports SB7's "fewer words" and short sections.
- **Tension:**
  - SB7's long-scroll wireframe has 7–9 sections. NN/g shows attention dropping sharply after the second screenful (74% of attention in screens 1–2). Lower sections only work for the minority who stay past 30 s, so they must be scannable in layer-cake form.
  - The stakes, value-proposition and explanatory paragraphs in SB7 sections should be heading-led. SB7 sometimes recommends a paragraph-style "explanatory paragraph" (a narrative paragraph), which NN/g predicts will be mostly unread.
- NN/g's "objective beats promotional" finding (+27% usability, 1997) argues against hype in SB7 copy. SB7 isn't hype by design, but it is emotional.

### Sources
- https://www.nngroup.com/articles/how-long-do-users-stay-on-web-pages/ [primary]
- Liu, White, Dumais, SIGIR 2010, doi:10.1145/1835449.1835513 [primary; I read NN/g's summary, not the paper]
- https://www.nngroup.com/articles/how-little-do-users-read/ [primary]
- https://www.nngroup.com/articles/how-users-read-on-the-web/ [primary]
- https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/ (2017) [primary]
- https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content-discovered/ (2006) [primary]
- https://www.nngroup.com/articles/layer-cake-pattern-scanning/ [primary]
- https://www.nngroup.com/articles/scrolling-and-attention/ [primary]
- https://www.nngroup.com/articles/first-impressions-human-automaticity/ [primary]

---

## 5. Landing-page checklists

### 5a. Unbounce Conversion Benchmark Report (2024)
- **Dataset:** 41,000+ landing pages, 464M+ unique visitors, 57M+ conversions, collected 23 Jul 2023 to 23 Jul 2024. The copy metrics are extracted by machine learning, per the methodology page.
- **Median conversion rate:** 6.6% across all industries. Industry medians range from 3.8% to 12.3%.
- **Correlations with conversion rate:**
  - Difficult words (3+ syllables): **−24.3%**. That is up from −15% in 2020.
  - Reading time: **−19.4%**.
  - Word count: **−18.6%**.
- **Reading level:**
  - Pages written at a 5th–7th-grade reading level convert at **11.1%**.
  - That is 56% higher than 8th–9th grade, and more than double the 5.3% for professional-level copy.
  - Exception: finance, where more complex language can help.
  - Effects are small in some verticals, such as cybersecurity SaaS and business services.
- **Earlier reports (2020):** also looked at sentiment and emotion. That reading is from memory; I didn't verify it this session.
- **Unbounce's copy guidance:**
  - Ecommerce: keep copy under 300 words.
  - Flesch reading ease ≥ 61 is "standard".
- **Observable on the page:** word count, Flesch reading ease and grade level, % of words with 3+ syllables, reading time. All can be computed from extracted text.
- **Evidence quality:**
  - **A−/B.** The dataset is very large, but the results are *correlational*.
  - There is confounding: simple pages may serve simple offers, and lead-gen pages differ from ecommerce.
  - Vendor bias: Unbounce sells landing-page builders and AI copy tools, so "shorter, simpler pages" suits its product.
- **Sources:**
  - https://unbounce.com/conversion-benchmark-report/ [primary]
  - https://unbounce.com/conversion-benchmark-report/methodology/ [primary]
  - https://prnewswire.com/news-releases/unbounces-2024-conversion-benchmark-report-proves-that-attention-spans-are-declining-and-so-are-conversion-rates-302239407.html [primary press release]

### 5b. Julian Shapiro: landing-page guide (julian.com, about 2019–2020)
- **julian.com returned 404 this session,** and web.archive.org can't be fetched from this environment. The points below come from search excerpts of julian.com plus secondary summaries.
- **Core equation:** **Purchase rate = Desire − (Labor + Confusion).**
  - Increase desire by showing value and the product in action.
  - Reduce labor with concise copy and fewer steps.
  - Reduce confusion with plain messaging and an obvious next step.
- **Hero:**
  - The hero is header + subheader + imagery.
  - "The header must be fully descriptive of what you're selling. Specificity is step one."
  - Test: if a visitor reads only the header, do they know exactly what you sell?
  - The subheader (1–2 sentences) expands on what makes the product special and how it works.
  - Show the product in action: screenshots or a demo, not stock art.
- **Objections:** identify the main buying objection and address it proactively, *before* people bounce. Social proof and FAQs are both used to handle objections.
- **CTA:** the nav-bar CTA and the above-the-fold CTA should make the *same* request (from Demand Curve / Shapiro material).
- **Copy testing:** test copy on outsiders and insiders.
- **Observable on the page:**
  - Is the header fully descriptive, meaning it names the product category and outcome? Or is it a vague slogan?
  - Is there a product image or demo in the hero?
  - Do the CTAs match?
  - Is there an objection-handling section or FAQ?
  - Word count, as a proxy for labor.
- **Evidence quality:** **C.** Practitioner opinion based on Demand Curve agency experience. No published A/B data in the guide. Bias: Demand Curve (Shapiro's growth agency and course) sells to startups.
- **Sources:**
  - https://www.julian.com/guide/growth/landing-pages [primary; 404 this session]
  - https://techcrunch.com/2021/12/21/demand-curve-how-ahrefs-homepage-educates-prospects-to-purchase [secondary, Demand Curve]
  - https://www.demandcurve.com/lessons/lp-section---hero [near-primary]

### Conflict with SB7 (both checklists)
- **The headline:** Shapiro's "fully descriptive header" can clash with SB7's emotive "aspirational identity" one-liners. Both agree the header must say *what you offer*. A good reconciliation: the header states the offer, and the subheader states the outcome or transformation.
- **Copy length:** Unbounce's reading-level and word-count findings support SB7's simplicity. The longer SB7 wireframe adds words, which correlates with lower conversion in Unbounce's data. That is correlational, so it is not a reason to drop sections, only to keep each section short.

---

## Cross-framework synthesis (for skill design)

| Concept | MECLABS | LIFT | CXL / Wynter | NN/g | Unbounce / Shapiro | SB7 |
|---|---|---|---|---|---|---|
| Clear offer in the first few seconds | v-clarity, "Where am I / What can I do / Why" (7 s) | Clarity | Clarity | 10-s decision, 57% of attention above the fold | fully descriptive header | Grunt test, header |
| Customer-specific relevance | m (via traffic) | Relevance | Relevance | – | – | Character + problem |
| Benefit / outcome | v-appeal | Value proposition | Value | – | Desire | Success |
| Differentiation | v-exclusivity | (within value proposition) | Differentiation | – | – | **weak / implicit** |
| Proof / trust | v-credibility, −a | Anxiety | Friction / objections | Fogg prominence | objection handling | Guide: authority |
| Empathy | – | – | – | – | – | Guide: empathy (unique to SB7) |
| Effort / steps | f | – | Friction | words read ↓ with length | Labor; word count | 3-step plan |
| Focus | – | Distraction | Distraction | – | single CTA request | Direct CTA repeated |
| Urgency / stakes | (i) | Urgency | – | – | – | Stakes / failure |
| Incentive | i (minor) | (Urgency, external) | – | – | – | Transitional CTA (lead magnet) |
| Readability / scannability | – | Clarity | – | F / layer-cake, 20% read, objective +27% | grade 5–7, fewer difficult words | "fewer words" |

### Suggested checkable criteria
These come from the above. Each is checkable from screenshots plus extracted text.
1. Hero answers what, for whom, the outcome and how to get it, in at most ~10 seconds of reading. Header ≤ ~12 words, specific.
2. Primary CTA visible above the fold on desktop and mobile. Its label describes the action. The same request appears in the nav and the hero.
3. One primary conversion action. Secondary or transitional CTAs are visually subordinate. Few exit links on campaign pages.
4. The customer and their problem are named in their own terms (relevance).
5. A differentiation claim that fails the swap test, meaning it wouldn't still be true with a competitor's name.
6. Proof near the claims it supports: specific numbers, named testimonials, logos. Anxiety-reducers sit next to forms and prices.
7. Friction: field count and steps. A 3-step plan for the process.
8. Scannability: heading-led sections. Headings front-load informative words. Bullets and bold. No walls of text.
9. Readability: Flesch reading ease ≥ ~60 or grade ≤ ~8 (outside finance). Low share of words with 3+ syllables. Keep word count lean.
10. Urgency only when honest. Flag fake timers and scarcity.
11. No false floor at the fold.
12. Rank recommendations with PXL-style binary scoring, adapted. Put each into a ResearchXL bucket: Just Do It vs Test.

---

## What I could not verify
- **MECLABS:**
  - How the 4/3/2/2/2 weights were derived. None is published.
  - The 10,000 vs 20,000 sales-paths discrepancy between MECLABS's own pages.
  - The friction length/difficulty split and the anxiety "proximity" correction, which are from memory of MECLABS course material.
  - The 2010 Q4 journal PDF was too large to fetch.
  - meclabs.com/about/heuristic returned only a title.
  - Sample sizes and significance for the 201% test weren't in the extracted text.
- **LIFT:** the airplane metaphor and the "27 sub-factors" list. Goward's book was not read.
- **CXL:**
  - cxl.com returned 403, so the PXL and ResearchXL details come via growthmethod.com and Speero.
  - The 1–5 star issue rating in the original ResearchXL is unverified.
- **Wynter:**
  - Whether Likert scoring is used. The guide emphasises qualitative themes, while a third-party summary says 1–5 Likert.
  - "Friction" as a fifth dimension appears in Laja's talks, not in the guide.
  - No primary Laja text defining "message-market fit" was found; only a secondhand definition.
- **Julian Shapiro:** julian.com returned 404 and the archive couldn't be fetched. All points come from search excerpts and summaries.
- **Unbounce:** the per-industry median values (only the range was given). The sentiment and emotion findings in earlier reports are unverified.
- **NN/g:** I read NN/g's summaries, not the Liu et al. paper or the Weinreich et al. paper directly. The participant count for the 2010 fold study was not stated.
