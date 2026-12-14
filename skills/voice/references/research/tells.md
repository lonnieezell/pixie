# AI-writing tells: catalogue with evidence

Research for a skill that audits web copy (marketing sites, landing pages,
product sites, blogs) so it reads as human-written. Compiled 2026-12-14.

Source-quality marks:
- **P**: primary (the paper, or the page itself, fetched this session)
- **S**: secondary summary (press, blog, search-result summary, or a paper
  cited by another paper)
- **[unverified]**: my background knowledge, not confirmed this session

How I read the sources: WebFetch returns a model's summary of each page, not
the raw text. Numbers below are as that summary reported them. Where a
number matters to a design decision, re-check it in the PDF.

---

## 0. Headline findings for the skill design

1. **Vocabulary lists go stale fast; structure lasts.** "Delve" fell from
   about March 2024, once people had named it (Geng & Trotta, P). Wikipedia
   now keeps per-model-era word lists that change about once a year (P).
   Expert human detectors kept catching humanized text after the
   vocabulary had been cleaned up (Russell et al., P). Build the skill
   around structure and content tells, and treat the word list as a
   versioned, swappable data file.
2. **Density, not presence.** Every major source says a single em dash,
   triplet or "not X but Y" proves nothing. Count per 1,000 words, and
   flag clusters.
3. **The biggest tell is content, not style.** Generic, positive and
   unspecific claims, padding, and importance asserted without evidence
   ("smoothing toward the statistically common"). Wikipedia puts this
   first (P), and Shaib et al. found relevance, density and tone the
   strongest predictors of human "slop" judgments (P). For marketing copy
   this overlaps with weak copywriting, so the fix is specificity.
4. **Tells shift by model generation.** By late 2026: em dashes are
   suppressed in the newest models, which now overuse commas and periods
   instead. "Rather than" and corrective framing are up. Promotional tone
   ("nestled", "vibrant") is now a *historical* sign. Wikipedia, P.
5. **AI-edited text looks different from AI-generated text.** Stylometric
   footprints mostly vanish when AI edits a human draft (Shan et al. 2026,
   P). Most marketing copy is a mix of the two, so a mechanical score will
   under-detect, and the reader-judgment tells carry the load.

---

## 1. Wikipedia: "Signs of AI writing" (WikiProject AI Cleanup)

URL: https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing (P,
fetched 2026-12-14; the page is about 250k characters and was read in three
chunks. Sections 7 to 10 (citations, edit summaries, misc.) are skipped as
Wikipedia-specific.)

### 1.1 Framing caveats (P)
- Descriptive, not prescriptive. Fixing surface signs alone "can make
  detection harder" but does not fix the underlying problem.
- "Most common signs as of October 2026": Markdown, AI edit summaries,
  hedging disclaimers, vague connection/association, and undue emphasis on
  primary-source identification.
- Humans perform near chance. One cited 2025 study found 57% recognition of
  AI text and 64% of human text. Expert annotators caught about 90% with
  about 3.3% false positives (this is Russell et al., see section 3).
- Human writing is itself drifting toward LLM style, which makes the
  comparison harder.

### 1.2 Content
| Tell | Watch phrases (verbatim from the page) | Caveat | Web-copy relevance |
|---|---|---|---|
| Undue emphasis on significance, legacy, broader trends | "stands/serves as", "is a testament/reminder", "pivotal/vital/significant/key role", "underscores its importance", "reflects broader", "setting the stage for", "marking/shaping the", "evolving landscape", "focal point", "deeply rooted" | Also: a hedge that concedes low importance, then asserts it anyway | **High**: "X is a testament to our commitment to…" is common in About pages |
| Claims of influence on discussions | "has shaped conversations/discussions/debate about" | Often in a triad | Medium (thought-leadership blogs) |
| Undue emphasis on notability / media coverage | "independent coverage", "featured/profiled in", "trade publications" | Human press releases do this too. The tell is talking *about* the sources rather than what they said | Medium: "As featured in" logos are normal; prose about coverage is not |
| Online presence | "maintains an active/strong digital presence" | Rare before 2024 | Low |
| **Superficial analyses** | Trailing -ing clause: "highlighting/underscoring/emphasizing…", "ensuring…", "reflecting/symbolizing…", "contributing to…", "fostering…", "enhancing…", "valuable insights", "align/resonate with" | Usually unattributed opinion | **High**: "…, ensuring a seamless experience for your team." Matches Reinhart's 5x participial-clause finding (see section 2.4) |
| Vague connection / association | "in connection with", "associated with", "particularly/widely associated" | One of the most common current signs | Medium |
| Vague attributions | "Industry reports", "Observers have cited", "Experts argue", "several sources" when few are cited | Examples on the page are getting old | **High**: "Studies show…" with no study named |
| Outline-like challenges/future conclusion | "Despite its… faces several challenges", "Despite these challenges", "Future Outlook" | The sign is the rigid formula, not mentioning challenges | Medium (blogs) |
| "Awards and recognition" section | "X and Y" headers | Humans write these too | Low |

### 1.3 Language and grammar
- **AI vocabulary density** (P). Master list: Additionally, align with,
  boasts (meaning "has"), bolstered, crucial, deep dive, delve, emphasizing,
  enduring, enhance, fostering, garner, highlight (verb), interplay,
  intricate/intricacies, landscape (abstract), meticulous(ly), pivotal,
  robust, showcase, tapestry (abstract), testament, underscore (verb),
  valuable, vibrant.
  Per-era lists (the page calls them approximate):
  - 2023 to mid-2024 (GPT-4): Additionally, boasts, bolstered, crucial,
    delve, emphasizing, enduring, garner, intricate, interplay, key,
    landscape, meticulously, pivotal, underscore, tapestry, testament,
    valuable, vibrant.
  - Mid-2024 to mid-2025 (GPT-4o): align with, bolstered, crucial,
    emphasizing, enhance, enduring, fostering, highlighting, pivotal,
    showcasing, underscore, vibrant.
  - Mid-2025 to mid-2026 (GPT-5): emphasizing, enhance, highlighting,
    showcasing, plus notability terms.
  - Mid-2026 onward (GPT-6; the page marks its source as unreliable):
    challenge, clearer, dependable, echoed, foster, leverage, matters,
    multifaceted, practical, prioritize, quietly, steady, universally. Also
    more periods and commas, and sentences of about 8 to 20 words.
  - Grok: causal, empirical, correlate, underscore.
  - Caveats (P): one or two words may be coincidence. Many in one edit is a
    strong tell. "Delve" declined sharply in 2025. Overuse of a word does
    not mean its synonyms are overused. Context matters (a literal
    underscore).
  - **Note for web copy:** the newest list (practical, dependable, steady,
    clearer, prioritize, leverage, matters) is ordinary marketing
    vocabulary. False positives will be high in B2B copy. Use only at
    density, and only alongside structural tells.
- **Avoiding "is/are/has" (copula avoidance)** (P): "serves as", "stands
  as", "marks", "represents", "boasts/features/maintains/offers a".
  **High** relevance: "Our platform serves as a hub…" Fix: "is".
- **Negative parallelisms** (P):
  - "Not just X, but also Y" / "not only… but also". Human "myth-busting"
    listicles use it too. The page calls it stereotypically AI in
    encyclopedic prose.
  - "Not X, but Y" / "It's not…, it's…" / "no…, no…, just…". Most
    noticeable when it recurs in one text.
  - "Y rather than X": "particularly common in recent LLM output" (2026
    examples). Humans use "rather than" routinely, so weigh it with other
    signs.
  - Web copy: **very high**. "It's not just a tool, it's a partner." "No
    setup, no hassle, just results."
- **Leads treating a list or broad title as a proper noun** ("X refers
  to…"). Low relevance.
- **Rule of three** (P): adjective triads and phrase triads, used to make
  shallow analysis look thorough. "Triplets alone are weak evidence."
  Stronger where people don't normally add flourishes. Web copy: triads are
  a legitimate copywriting device ("Fast. Simple. Secure."), so flag only
  repeated triads, or triads whose items are interchangeable.

### 1.4 Style (P)
- Title Case In Headings (where sentence case is the house style).
- Overused boldface, sometimes as literal `**asterisks**`.
- **Inline-header vertical lists**: each bullet opens with a bolded label
  and a colon. Web copy: **high**, the default AI feature-list shape.
- Wrong heading levels (several H1s). Relevant to web pages (an SEO and
  a11y issue as well).
- Emoji at the start of headings or list items. **High** for landing pages
  and LinkedIn-style blogs.
- Curly quotes and apostrophes where the house style is straight. **Low**
  for web: most CMSs and typographers *want* curly quotes. Only meaningful
  when one page mixes curly and straight (pasted chunks).

### 1.5 Communication meant for the user (P)
- Chatbot residue: "I hope this helps", "Certainly!", "Would you like…",
  "let me know". **Unambiguous** when it appears in published copy.
- Hedging disclaimers by era: 2023-24 "it's important to note"; 2024-25
  "not widely documented", "maintains a low profile"; mid-2026 on: "rather
  than", "does not establish", "should not be confused with".
- Placeholders: "[Company Name]", "INSERT_SOURCE_URL", "2025-XX-XX",
  example.com links. **Unambiguous**, and machine-checkable.

### 1.6 Markup irregularities (P)
- Markdown leakage: `**bold**`, `#` headings, `---` dividers,
  `[text](url)`, triple backticks. Unambiguous when it renders literally.
- Leaked citation tokens: "contentReference[oaicite:1]",
  "utm_source=chatgpt.com" (section 7.6). Unambiguous. Check link hrefs on
  web pages for `utm_source=chatgpt.com` and similar.

### 1.7 Signs of *human* writing (P), useful as "what to add back"
- Simple "there is a", "it has a".
- Plain words: "wrote" not "authored", "died" not "passed away".
- Superlatives and definite claims: "the only", "was the first".
- Qualifiers: "very", "perhaps", "tends to".
- Wordy constructions: "in order to", "the fact that".
- Text dated before 2022-11-30 cannot be AI (a Wayback check helps here).

### 1.8 Ineffective indicators: do NOT flag these (P)
- Perfect grammar. Mixed casual and formal register. Prose that is
  "bland" or "robotic". "Fancy" academic prose in general. Transition words
  alone. Unsourced content.
- The page warns that false accusations, the Dunning-Kruger effect and
  confirmation bias distort judgment. For the skill: never tell an
  operator "this was written by AI". Say "this reads as generated" and give
  the specific tell.

### 1.9 Historical indicators: weaker now (P)
- **Promotional language (2023-2025)**: "boasts a", "vibrant", "rich",
  "profound", "nestled", "in the heart of", "groundbreaking", "renowned",
  "diverse array". Now rare unless the model is asked for it, but it is
  still *the* AI register for marketing prompts, which do ask for it. Keep
  it for web copy.
- Knowledge-cutoff statements ("as of my last update"): 2022-23.
- Section summaries: "In summary", "In conclusion", "Overall". Fewer
  after 2024, but older cheap models still produce them.
- Prompt refusals ("as an AI language model").
- **Em dashes (2022 to September 2026)**: used far more than nonprofessional
  human writers do, usually spaced, in place of commas, parentheses or
  colons. From September 2026 the latest models were "increasingly
  hard-coded to avoid em dashes". Side effect: they also dropped other
  varied punctuation, so **an excess of commas and periods** is now its own
  tell. The page cites a July 2026 study finding Claude used em dashes
  more than professional writers and ChatGPT fewer (study not identified
  this session).
- Abrupt cutoffs.
- **Elegant variation / synonym cycling**: older models' repetition
  penalty made them swap synonyms for one referent ("the company… the
  firm… the organization… the brand"). Non-native writers do this too
  (it is taught in Italian schools, for example).

---

## 2. Academic studies of LLM style

### 2.1 Kobak et al., "Delving into excess vocabulary" (P)
- arXiv 2406.07016 (v5, July 2025); *Science Advances* 11(27), 2 July
  2025. https://arxiv.org/abs/2406.07016 ,
  https://arxiv.org/html/2406.07016v5
- Method: 15M+ PubMed abstracts, 2010-2024. Counterfactual
  "excess frequency" of each word in 2024 compared with an extrapolation of
  pre-LLM trends.
- 2024 excess words: 454 in total (343 lemmas). **379 of them are style
  words, 66% verbs and 14% adjectives.** Earlier excess-word events (Covid,
  Ebola) were content nouns. Here the shift is in style.
- Rare words by frequency ratio r: **delves r=28.0, underscores r=13.8,
  showcasing r=10.7**.
- Common words by frequency gap δ: potential 0.052, findings 0.041, crucial
  0.037.
- Common marker set: across, additionally, comprehensive, crucial,
  enhancing, exhibited, insights, notably, particularly, within.
- Lower bound: at least 13.5% of 2024 abstracts were LLM-processed, up to
  40% in some subcorpora.
- The authors note that native speakers may scrub LLM words better, so the
  method under-counts. That supports the point that word lists are easy to
  evade.

### 2.2 Liang et al. (P/S)
- "Mapping the Increasing Use of LLMs in Scientific Papers", arXiv
  2404.01268 (P): 950,965 papers, 2020 to Feb 2024. LLM-modified content up
  to 17.5% in CS and 6.3% in maths and Nature. Population-level
  distributional estimate, not a per-document detector.
- "Monitoring AI-Modified Content at Scale" (peer reviews, ICLR/NeurIPS),
  arXiv 2403.07183 (S, via Stanford HAI): adjectives such as
  "commendable", "innovative", "meticulous", "intricate", "notable",
  "versatile" are over-represented in AI-modified reviews. Also found:
  more AI text near deadlines and in reviews with fewer scholarly
  citations [the last two are unverified].
- Gray 2024 (S): "commendable", "meticulous", "intricate" up 30% or more
  in 2023, "intricate" up 117%.
- A 2025 PMC full-text study (S): the share of papers using "underscore" 6+
  times rose by more than 10,000% from 2022 to 2025, "intricate" by 5,400%,
  "meticulous" by 2,800%. Source:
  https://link.springer.com/article/10.1007/s11192-026-05601-5 or
  arXiv 2509.09596 (not opened).
- Marketing relevance: the **evaluative-adjective** tell (commendable,
  innovative, comprehensive, seamless) carries straight over to product
  copy.

### 2.3 Juzek & Ward, "Why does ChatGPT 'delve' so much?" (P)
- COLING 2025; arXiv 2412.11385. https://arxiv.org/html/2412.11385v1
- 21 focal words: delve(s/d/ing), showcasing, showcases, boasts,
  underscore(s/ing), comprehending, intricate, intricacies, surpassing,
  surpasses, garnered, emphasizing, realm, groundbreaking, advancements,
  aligns.
- Cause: not architecture, algorithm or training data. Mixed evidence for
  RLHF. Llama-2-Chat found focal-word abstracts less "surprising" than
  Llama-2-Base did. In an online study, people disliked "delve" in
  particular.
- **Across model versions**: in GPT-4o-mini compared with GPT-3.5, "boasts"
  was no longer overused, "delve" was less overused, and "underscore" rose
  significantly. This is direct evidence that word lists drift.
- Follow-up, arXiv 2508.01930 (S): links learning from human feedback more
  firmly to lexical overuse.

### 2.4 Reinhart et al. 2025, PNAS, "Do LLMs write like humans?" (P)
- PNAS 122, e2422455122 (25 Feb 2025); arXiv 2410.16107.
  https://arxiv.org/html/2410.16107v2
- Method: parallel corpora. Models were given a human text's first chunk
  and asked to continue "in the same style, tone, and diction". 66 Biber
  features. Llama 3 8B/70B base and instruct, GPT-4o, GPT-4o-mini.
- Effect sizes for GPT-4o compared with humans:
  | Feature | Rate ratio | Cohen's d |
  |---|---|---|
  | Present participial clauses ("…, revealing a…") | ~5.3x | 1.38 |
  | "That" clauses as subject | ~2.6x | 0.77 |
  | Nominalizations (-tion, -ment, -ness) | ~2.1x | 1.23 |
  | Phrasal coordination ("X and Y" noun pairs) | ~1.9x | 0.81 |
  | Agentless passive | ~0.5x (under-used) | n/a |
  - GPT-4o also avoids clausal coordination and over-uses downtoners.
  - Instruct Llama: participial clauses 2-5x, nominalizations 1.5-2x.
  - **Base models are close to human.** The style comes from instruction
    tuning.
- Vocabulary (GPT-4o rate compared with human): camaraderie ~162x,
  tapestry ~155x, intricate ~119x, palpable ~95x.
- Classifier: 66% accuracy across 7 sources (chance is 14%). Human against
  one specific LLM: 93-98%.
- Interpretation: LLMs write in an "informationally dense, noun-heavy
  style" even when asked to imitate another style. **Prompting to match a
  style did not remove it** (the whole study was under a match-the-style
  prompt).
- **Key point for the skill:** the participial-clause finding is the
  academic basis for Wikipedia's "superficial analysis" tell. It is the
  most robustly quantified structural tell, and it can be approximated by
  regex (`, [a-z]+ing\b` after a main clause).

### 2.5 Em dash studies (2026)
- Freeburg, "The Last Fingerprint: How Markdown Training Shapes LLM Prose",
  arXiv 2603.27006 (P, abstract): 12 models from 5 providers. Telling a
  model to avoid markdown removed headers, bullets and bold, but **em dashes
  persisted**. The rate ran from 0.0 per 1k words (Llama) to 9.1 per 1k
  (GPT-4.1 *under suppression*). Explicit bans failed in some models. The
  tendency is present before RLHF. The author argues the em dash is
  "markdown leaking into prose".
- Czuma, arXiv 2606.29540 (P, abstract): 69,632 medRxiv preprints.
  Em-dash prevalence in Discussion sections went from 4.23% before
  ChatGPT to 11.58% after (OR 2.96). By year: about 4% in 2023, 8.0% in
  2024, 20.3% in 2025. The author says it is "a population-level
  indicator, not a per-paper detector". **Humans are adopting the em dash
  too**, so false positives are rising.
- Graphite (via Inc., S): newest models use em dashes 95-99% less than
  their predecessors. Matches Wikipedia's "September 2026" note.
- Blog measurements (S): Claude about 12 per 1k words, roughly 4.5 times
  a modern human writer. Another blog found Claude dropped semicolons
  entirely and cut colons back.
- **Upshot:** em-dash density is still a useful signal for copy written
  with 2023 to mid-2026 tools, which is most live web copy today. It is
  falling for new copy, and it has a real false-positive rate among
  professional writers, who use em dashes legitimately. Use it in a
  cluster only. Watch for the *replacement* tell: monotonous comma-and-
  period punctuation with no semicolons, colons, parentheses or dashes.

### 2.6 Antithesis / "not X but Y" studies
- Zamaraeva, Gude, Santos-Ríos, Gómez-Rodríguez, "I would rather quit NLP
  than read another paper like this: The rise of antithesis in NLP papers",
  arXiv 2610.10092, Oct 2026 (P, abstract):
  - "rather than" is 7x more frequent in 2026 ACL-style papers than in
    2019, and higher still in GPT-written versions.
  - Blind annotators: almost no annoying uses in 2019, about 1 in 10 uses
    annoying in 2026. They seldom agreed on *which* uses, but about half of
    2026 papers had at least one use that annoyed each annotator.
  - "Annoying uses describe the rejected alternative less favorably". That
    is a usable heuristic: a straw-man X.
  - Preference raters and reward models *favor* the construction, and
    "be honest" instructions increase it. Proposed cause: pairwise
    preference training rewards one disavowal per response but never pays
    the cost across a whole text.
- Boggia, "Artificial Epanorthosis", arXiv 2607.21498 (S, via PsyPost):
  Claude models against humans per 10k words. Oratory 33.5 against 14.9
  (driven by Sonnet and Opus). Informal Q&A 1.3 against 8.2 (*under*-use).
  Essays and journalism about even. **No human baseline for promotional
  writing.** The detector was 82% accurate on model text and 17% on human
  text, so regex detection of the construction is crude. One prompt
  instruction cut oratory use by about 73%, but promotional use did not
  drop significantly.
- Druck et al. 2026 (S, cited via another paper, not verified): 10k human
  web articles against 90k LLM articles; corrective framing ("rather than",
  "not just", "not simply", "does not") at about 12x the human rate for one
  GPT-6 variant.
- The Atlantic (S, via aiweekly): calls negative parallelism the most
  recognizable and stubborn tell. OpenAI's Laurentia Romaniuk calls it
  "contrastive phrasing" and says OpenAI is working on it.
- **Upshot:** strong evidence that it is overused, and that the overuse
  depends on genre. Persuasive and oratorical registers are worst, and
  that is close to marketing copy. Judge it by density and by whether X is
  a straw man.

### 2.7 Burstiness, lexical diversity, homogenization
- Sentence-length burstiness (CV of sentence length): Tarım & Onan, arXiv
  2507.10475 (P): human abstracts 0.334, LLaMA generation 0.307, LLaMA
  rephrase 0.244. Diffusion models are closer to human on some metrics.
  The paper defines burstiness inconsistently. Evidence for "low
  burstiness" is **directional but modest**.
- Lexical diversity: **mixed, and against the folk belief**. Tarım & Onan
  found LLaMA generation TTR 0.883 against 0.770 for humans (*higher*).
  Shan, Lee & Hao, "AI Writers Have a Consistent Stylometric Footprint, but
  AI Editors Do Not", EMNLP 2026, arXiv 2608.27855 (P, abstract): entropy
  and lexical diversity separate AI-*generated* text across 8 LLMs and 5
  domains, with "joint increase", but AI-*edited* text shows only a small
  lexical-diversity increase and lower entropy, and is hard to separate
  from human text. **Do not use "low lexical diversity" as a tell.** Use
  repetition of stock *phrases* instead.
- Russell et al. experts (P): "human sentence length varies more",
  "paragraphs of similar length".
- Wikipedia's mid-2026 note (P): new models write sentences of about 8 to
  20 words with more commas and periods. That is uniformity in a narrow
  band.
- Homogenization: Sourati et al., "The Shrinking Landscape of Linguistic
  Diversity in the Age of LLMs", arXiv 2502.11266 (S): variance in writing
  complexity across platforms dropped after ChatGPT. Rewrites keep meaning
  but narrow variation, and author-trait prediction fell about 6%.
  Published in *Nature Human Behaviour* per a USC release (S). Review: arXiv
  2508.01491 (S), 130+ studies.
- Stylometry on short samples: arXiv 2507.00838 (S, not opened) reports
  that LLM text is more grammatically standardized.

### 2.8 Vocabulary drift over generations (synthesis of P sources)
- Geng & Trotta, "Human-LLM Coevolution: Evidence from Academic Writing",
  Findings of ACL 2025, arXiv 2502.09606 (P via search summary): "delve"
  and "intricate" fell from about March-April 2024. The timing matches
  when the words were *publicly called out*, not new model releases.
  "Significant" kept rising. Leiter et al. (Dec 2024) also saw "delve"
  fall (S).
- Juzek & Ward: "boasts" dropped out and "underscore" rose between GPT-3.5
  and 4o-mini (P).
- Wikipedia era lists (P): nearly no overlap between the 2023 list and the
  mid-2026 list.
- Language Log (S): "delve" is large in ratio but small in absolute terms.
  There were 5,526 uses against 108,616 for "explore" in 2024.
- **Implication:** a word list has a half-life of about 12-18 months, and
  people scrub notorious words by hand. Structural patterns (participial
  tails, corrective framing, inline-header bullets, triads, formulaic
  conclusions) have persisted from GPT-3.5 to GPT-6, and they survived
  paraphrasing and humanizing in Russell et al.

---

## 3. Russell, Karpinska & Iyyer 2025: what expert humans notice (P)

"People who frequently use ChatGPT for writing tasks are accurate and robust
detectors of AI-generated text", ACL 2025 (long), arXiv 2501.15654.
https://arxiv.org/html/2501.15654v2

- Setup: 300 non-fiction articles (GPT-4o, Claude, o1), annotators gave a
  label and an explanation. Five "experts" were heavy LLM users (editing,
  copywriting).
- Results: expert majority vote TPR 99.3%, FPR 0% (1 of 300 wrong).
  Individual experts averaged TPR 92.7% and FPR 4.0%. Non-experts averaged
  TPR 56.7% and **FPR 51.7%**, near chance and overconfident. Only Pangram
  matched the majority vote. GPTZero had TPR 85.3%, Binoculars 66.7%.
- **Robust to evasion:** paraphrasing did not hurt experts. Mentions of AI
  vocabulary actually *rose* to 88% of correct explanations. Humanizing
  o1-Pro with a guidebook drawn from the experts' own clues still got 100%
  majority-vote accuracy. Vocabulary clues fell to 42%, and experts
  switched to other cues (for example, overuse of "Dr."/"Prof." titles).
  Their confidence fell.
- **Clue categories, as share of expert explanations** (Table 17):
  | Category | % | What experts meant |
  |---|---|---|
  | Vocabulary | 53.1 | Overused AI words and phrases |
  | Sentence structure | 35.9 | "not only… but also", consistent triplets, low variation in sentence length |
  | Grammar & punctuation | 24.8 | Too clean. Human text has small errors and varied punctuation (dashes, ellipses) |
  | Originality | 23.7 | Safe and predictable, no surprises, no humor |
  | Quotes | 22.3 | Quotes too formal and uniform, and in the same voice as the prose |
  | Clarity | 19.5 | Over-explaining, irrelevant detail, telling not showing |
  | Formatting | 15.0 | Uniform: capitalized headings, bolded lists, paragraphs of equal length |
  | Conclusions | 13.1 | Repetitive, overly optimistic summary. Humans end more abruptly |
  | Formality | 12.3 | No contractions, filler, slang or abbreviations |
  | Names & titles | 11.7 | Same stock names (Emily, Sarah in 63-70% of GPT-4o and Claude articles), uniform titles. Real brands and specific names read as human |
  | Tone | 9.3 | Always neutral or positive, flat emotion |
  | Introductions | 7.3 | Generic or scene-setting openers |
  | Factuality | 7.2 | Errors and hallucinations |
  | Topics | 3.1 | Avoids dark topics |
- Note on punctuation: in early 2025 the experts said AI *avoids* dashes and
  ellipses (P, Table 17). That conflicts with the em-dash tell. Model
  behaviour differs, which is one more reason not to rely on em dashes.
- **Expert AI-vocabulary list (Table 12), abridged:** nouns: landscape,
  realm, tapestry, testament, journey, quest, roadmap, toolkit, nuance,
  significance, multifaceted. Verbs: delve/dive into, elevate, embrace,
  empower, enhance, ensure, foster, harness, navigate, resonate,
  revolutionize, seamlessly, tailor, transcend, underscore. Adjectives:
  comprehensive, crafted, crucial, curated, elegant, essential,
  groundbreaking, meaningful, paramount, pivotal, powerful, profound,
  robust, seamless, transformative, vibrant, whimsical. Adverbs:
  additionally, moreover, aptly. Phrases: "in a world where", "it's not
  about ___ it's about ___", "not only ___ but also", "paving the way",
  "when it comes to", "it's important to note", "simple yet ___", "packs a
  punch", "in conclusion".
  **Marketing overlap is heavy:** elevate, empower, harness, seamless,
  tailor, curated, crafted, transformative, journey, roadmap, toolkit,
  "in a world where". These are also stock *human* marketing clichés, so
  the fix (be specific) is the same whoever wrote the line.
- **Humanizer guidebook rules** (Table 11/13, paraphrased by the fetch):
  mix sentence types. Use headers sparingly. Don't bold-plus-colon every
  bullet. Avoid flowery, positive, uplifting tone. Don't open with a
  scene-setting clause or an expert quote. Don't summarize at the end, and
  endings need not tie up. Don't start paragraphs with "For now" or "In the
  end". Prefer named places, people, brands and statistics.
- **Takeaway for the skill:** what persists after humanizing is *content
  and shape* (quote style, names, uniform formatting, safe tone, tidy
  optimistic ending, no specifics). An LLM critic can be prompted with this
  category list as a rubric. Expert-level detection is possible, but only
  by readers who know the patterns.

---

## 4. Existing humanizer / anti-slop tools

### 4.1 blader/humanizer (Claude skill) (P)
https://github.com/blader/humanizer. Built on Wikipedia's page plus El
Attar et al. and Rallapalli et al. (style across 8 genres and 11 models,
not opened). 26 patterns in 6 groups:
- A. **Staging instead of stating**: not X but Y. One-line closers and
  dramatic fragments. Sayings that only sound deep. A staged run-up before
  the point. Arguing with no one.
- B. **Rhythm by rule**: forced triads. Repeated sentence openings. Dashes
  as the all-purpose connector. Stacked qualifiers. Hyphenated pairs
  everywhere. Passive voice and missing subjects.
- C. **Inflation and borrowed authority**: AI words. Inflated significance.
  Vague connections. Shallow -ing phrases. Sales language. Borrowed
  authority. Avoiding is/are/has.
- D. **Formatting by rule**: decorative bold, decorative headings, curly
  quotes.
- E. **Leftovers**: chatbot residue. Knowledge-limit disclaimers. A heading
  repeated in the first sentence. Writing about the document instead of
  its subject.
- F. **Wrong reader**: re-explaining what the reader knows.
- Novel: **voice calibration from 2-3 sample paragraphs** (style from the
  sample, substance from the draft). Warns that rewrites can add facts,
  and offers a "strict copyedit" mode limited to supplied facts. Has a
  review-only mode. States its aim is readability, not detector evasion.
  Honest about its evidence: 16/16 blind preference, but the judges were
  all from one model family, and detectors still flagged most output.

### 4.2 hardikpandya/stop-slop (P, README only)
https://github.com/hardikpandya/stop-slop (~19.6k stars)
- Bans throat-clearing openers, emphasis crutches, business jargon,
  adverbs, vague declaratives and meta-commentary. Structures: binary
  contrasts, negative listings, dramatic fragmentation, rhetorical setups,
  false agency, a distant narrator, passive voice. Sentence rules: no
  Wh- sentence openers, no em dashes, no staccato fragments, no lazy
  extremes.
- Novel: a **5-dimension 1-10 rubric**: Directness, Rhythm, Trust
  (respects the reader), Authenticity, Density. Below 35/50 means revise.
  Reference files are split into phrases, structures and examples, which
  is a good progressive-disclosure layout.
- Caution: "ban all adverbs" and "no em dashes" are blunt rules. Their
  false-positive cost is high for good human copy.

### 4.3 Sam Paech: antislop-sampler, slop-forensics, slop-score (P)
- Antislop sampler: https://github.com/sam-paech/antislop-sampler , paper
  "Antislop" (Paech, Roush, Goldfeder, Shwartz-Ziv), arXiv 2510.15061,
  ICLR 2026. Backtracking sampler that suppresses phrases at inference.
  **Some patterns are over 1,000x more frequent in LLM text than human.**
  Its FTPO fine-tune cuts slop about 90%. Lists in the repo:
  `slop_words_2025-04-07.json`, `slop_phrases_2025-04-07.json`,
  `slop_regexes.txt` (which includes a "not x, but y" regex). The author
  says the auto list is "not well optimised", so build your own.
  Examples: kaleidoscope, symphony, "testament to", "a tapestry of",
  Elara.
- slop-forensics: https://github.com/sam-paech/slop-forensics . Per-model
  over-represented words and stop-word-free bi- and trigrams, a "Slop
  Index", and phylogenetic clustering of models by slop profile. Examples
  are fiction-heavy ("barely whisper", "heart pounding chest").
- slop-score (EQ-Bench): https://github.com/sam-paech/slop-score , with an
  in-browser tool at eqbench.com/slop-score.html. Weighted composite:
  **60% slop words, 25% not-X-but-Y, 15% slop trigrams.** The not-X-but-Y
  detector is 10 surface regexes plus 35 patterns over a POS-tagged stream
  (wink-pos-tagger). It also reports MATTR-500 lexical diversity,
  Flesch-Kincaid, sentence and paragraph length, n-gram repetition. The
  human profile and lists are MIT-licensed, so **we could reuse the
  not-X-but-Y regex set**. The lists were built from creative writing and
  essays, not marketing. Hemingway-bench (Surge, S) criticises EQ-Bench's
  judge for rewarding heavy literary devices.

### 4.4 Other
- Shaib, Chakrabarty, Garcia-Olano, Wallace, "Measuring AI 'Slop' in Text",
  arXiv 2509.19163 (P). Expert-derived taxonomy: **Information utility**
  (density, relevance), **information quality** (factuality, bias),
  **style quality** (repetition, templatedness, coherence, fluency,
  verbosity, word complexity, tone). The strongest predictors of a "slop"
  label are **relevance, density and tone**. For news, add verbosity and
  coherence. **LLM judges and automatic metrics reproduce human slop
  judgments poorly**, so an LLM critic needs a concrete rubric and quoted
  evidence. Agreement on binary labels was low to fair; on spans it was
  moderate to high. Span-level findings are more reliable than whole-page
  verdicts.
- petergyang/no-ai-slop (S, not opened).

---

## 5. Synthesis: proposed taxonomy for a web-copy audit

Evidence strength: **A** = quantified in peer-reviewed or multiple primary
studies; **B** = one study or an authoritative curated guide (Wikipedia);
**C** = practitioner consensus or anecdote.
FP = false-positive risk in professional human marketing copy.

### 5a. Machine-checkable (regex, counts, DOM)

| # | Tell | Check | Evidence | FP risk | Rule of use | Fix direction |
|---|---|---|---|---|---|---|
| M1 | Chatbot residue | "I hope this helps", "Certainly!", "Great question", "Would you like me to", "as an AI", "as of my last update" | B (Wiki) | ~0 | Any hit is a finding | Delete |
| M2 | Placeholders | `\[(Company|Your|Insert)[^\]]*\]`, `XX-XX`, `INSERT_`, `example\.com`, `lorem ipsum` | B | ~0 | Any hit | Fill in or delete |
| M3 | Markdown / token leakage | Literal `**`, `##`, ```` ``` ````, `[x](y)` in rendered text. `oaicite`, `contentReference`, `utm_source=chatgpt.com` / `openai` / `perplexity` in hrefs | B | ~0 | Any hit | Fix render. Strip params |
| M4 | AI vocabulary density | Versioned word list (sec. 1.3, 2.1, 3); count per 1k words | A (Kobak, Liang, Juzek, Reinhart) | **Medium-high** for marketing (elevate, seamless, robust are human clichés too) | Flag at ~3+ hits per 300 words, or 2+ in one sentence. Report as a cliché either way | Replace with the concrete claim the word stands in for |
| M5 | Trailing participial "significance" clause | `,\s+(highlighting|underscoring|emphasizing|showcasing|ensuring|reflecting|fostering|enhancing|enabling|empowering|making it|allowing)\b` | **A** (Reinhart 5.3x, d=1.38) + B (Wiki) | Low-medium | Flag each. Page-level problem at about 1 per 150 words | Cut the tail, or make it a sentence with a fact |
| M6 | Corrective framing / negative parallelism | "not (just|only|simply|merely) … but", "it'?s not … it'?s", "isn'?t (about )?… (it'?s|—)", "no X, no Y, just Z", "rather than", "more than just" | **A** (Zamaraeva 7x; slop-score 25% weight) + B | Medium: legitimate positioning copy ("not a CRM, a ...") | One per page is fine. Flag 2+ per page, any per section header, or a straw-man X | State Y directly. Keep one real contrast against a real alternative |
| M7 | Inline-header bullets | `<li>` starting with `<strong>`/`<b>` + colon, ≥3 in a list, repeated across sections | B (Wiki) + B (Russell formatting 15%) | Medium (common in human feature lists) | Flag when it is the *only* list shape on the page | Vary the shape. Cut the labels. Use prose for a one-idea list |
| M8 | Em-dash density | Count `—` and spaced ` – ` per 1k words | B (Freeburg, Czuma, Wiki) | **High** (pros use them, and human use is rising) | Cluster signal only: more than ~5 per 1k words *and* other tells | Swap some for periods, commas, colons, parentheses |
| M9 | Punctuation monotony (2026+) | Ratio of `;:()—` to sentences ≈ 0 over 500+ words | C (Wiki mid-2026 note, blogs) | Medium | Cluster signal only | Let some sentences breathe with a colon or an aside |
| M10 | Sentence-length uniformity | CV of sentence length < ~0.3 over 15+ sentences; share in the 8-20 word band | B-C (Tarım & Onan modest; Russell; Wiki) | Medium (short web sections are naturally uniform) | Page-level, needs 15+ sentences | Mix in a short punchy sentence and one longer one |
| M11 | Paragraph-length uniformity | CV of paragraph word counts | C (Russell formatting) | Medium | Cluster only | Vary |
| M12 | Copula avoidance | "serves as", "stands as", "acts as a", "functions as", "boasts", "represents a" | B (Wiki) | Low-medium | Flag at 2+ | Use "is" or "has" |
| M13 | Triads | Three comma-separated adjectives or phrases + "and"; three-fragment headlines | B (Wiki, Russell) | **High**: triads are a classic copy device | Flag at 3+ triads per page, or interchangeable items | Keep the strongest item, or use two, or four specific ones |
| M14 | Formulaic openers/closers | "In today's (fast-paced|digital|ever-evolving)", "In a world where", "When it comes to", "In conclusion", "In summary", "Ultimately,", "The future of X is" | B (Wiki, Russell Table 12) | Low-medium | Any opener hit. Closers at 1+ | Open with the reader's problem or a fact. End on the CTA or a concrete next step |
| M15 | Hedging/didactic phrases | "It's important to note", "It's worth noting", "Remember that" | B | Low | 1+ | Delete |
| M16 | Title Case headings / emoji-led headings and bullets | Heading case, leading emoji | B (Wiki) | Medium (title case is a legitimate house style) | Only when inconsistent, or emoji on every item | Pick one case. Drop decorative emoji |
| M17 | Bold overuse | Share of words or sentences in `<strong>` | B (Wiki) | Medium | Bold in most paragraphs | Bold only the single scannable claim |
| M18 | Vague attribution | "Studies show", "Experts (say|agree)", "Research suggests", "Industry leaders" without a link or name nearby | B (Wiki) | Low | Any hit with no citation | Name the source and number, or cut |
| M19 | Synonym cycling | Same referent named 3+ ways in a section (the platform, the solution, the tool) | B (Wiki, historical) | Medium (non-native writers) | Cluster only | Pick one name, ideally the product name |
| M20 | Mixed quote styles | Curly and straight quotes on one page | C | Low | Signals pasted chunks, not AI as such | Normalize |

Dropped on purpose: **low lexical diversity / TTR** (the evidence points
the other way, Shan et al. and Tarım & Onan). **Perfect grammar** (Wiki
lists it as ineffective). **Detector scores** (Wiki: not valid grounds).

### 5b. Needs a reader's judgment (LLM critic with rubric, quoting spans)

| # | Tell | Evidence | FP risk | What the critic looks for | Fix direction |
|---|---|---|---|---|---|
| J1 | **Generic / unspecific claims** ("smoothing") | **A-B** (Wiki opening principle; Shaib density/relevance strongest; Russell originality 23.7%, clarity 19.5%) | Low: generic is bad whoever wrote it | Sentences that would be true of any competitor. No numbers, names, mechanisms or examples | Swap in the specific fact. If none exists, cut the sentence. Flag it as a question for the operator; never invent facts |
| J2 | Inflated significance / legacy | B (Wiki 2.1) | Low-medium | "testament to", "pivotal role", "transforming the way…", mission-statement grandeur not backed by proof | Shrink to the actual claim plus proof |
| J3 | Uniform positive tone, no friction | B (Russell tone 9.3%, Shaib tone) | Medium (brand voice may be upbeat on purpose) | No admitted trade-offs, no "who it's not for", every sentence the same emotional pitch | Add one honest limit or edge. Vary the register |
| J4 | Tidy optimistic conclusion | B (Russell 13.1%; Wiki section summaries, "Despite challenges…") | Low | Final paragraph restates the page or gestures at the future ("The future is bright…") | End on the CTA or a concrete next step |
| J5 | Generic or scene-setting intro | B (Russell 7.3%; humanizer A4 staged run-up) | Low | "In today's…", a rhetorical question, a run-up before the point | Lead with the reader's problem or the outcome |
| J6 | Straw-man contrasts | A-B (Zamaraeva: annoying uses disparage X) | Medium | "Not X but Y" where nobody believed X | State Y directly |
| J7 | Uniform testimonials / quotes | **B** (Russell quotes 22.3%, survived paraphrasing) | Low | Testimonials that share the page's voice, are grammatically perfect, use the same vocabulary, have stock names (Sarah, Emily) or vague titles | Use real verbatim quotes with full names, roles and companies. If they are invented, that is a trust and legal issue, so flag it hard |
| J8 | Stock names and personas in examples | B (Russell names 11.7%: Emily/Sarah 63-70%) | Low-medium | Example customers named Sarah, Alex, Elara. Unnamed "a leading company" | Real or distinctive names, real brands |
| J9 | Over-explaining / wrong reader | B (Russell clarity; humanizer F26; Shaib verbosity) | Low | Defining terms the audience knows. Restating the headline in the subhead | Cut |
| J10 | No originality / no voice | B (Russell originality) | Medium (subjective) | Nothing surprising, no humor, no opinion, nothing a competitor wouldn't say | Add a point of view, a specific anecdote, a sharp line |
| J11 | Formality without contractions | B (Russell formality 12.3%) | Medium (some brands want formal) | No contractions, no plain verbs ("utilize", "leverage") | Contract where the brand voice allows. Use plain verbs |
| J12 | Staged fragments / one-line zingers | C (humanizer A2, stop-slop) | Medium (a legit copy device) | "The result? Pure magic." "Simple. Powerful. Yours." repeated as section closers | Keep at most one |
| J13 | Heading echoed in first sentence | C (humanizer E24) | Low | H2 "Seamless integrations" then "Our seamless integrations…" | Start with new information |
| J14 | Writing about the page instead of the subject | C (humanizer E25) | Low | "In this article we'll explore…", "This page covers…" | Delete. Start with the content |
| J15 | Feature lists dressed as analysis | B (Wiki 2.3 + triads) | Medium | Bullets of interchangeable benefits ("Boost productivity", "Streamline workflows", "Drive growth") | One concrete outcome per item, or merge |

### 5c. Scoring and reporting guidance
- **Score by density and clusters, per section.** Rough triage: M1-M3 are
  defects by themselves. Everything else needs about 3+ distinct tells in
  a section, or a page-level rate above threshold. Report the count and
  quote the spans. Shaib et al. found span-level agreement much higher
  than whole-text verdicts.
- **Never claim authorship.** Say "reads as generated / templated", and
  name the tell. Non-expert humans have about a 50% false-positive rate
  (Russell). Wikipedia warns about false accusations.
- **The fix matters more than the flag.** About 80% of the fixes come down
  to one move: replace the generic with the specific (fact, number, name,
  mechanism, example). Where the page lacks the fact, the skill should
  *ask the operator*, not invent one. humanizer warns that rewrites can add
  unverified facts.
- **Version the word list** (`ai-vocab-2026.txt`, with an era tag per
  entry) and keep it out of the core prompt. Structural tells (M5, M6, M7,
  M10, J1-J7) go in the core.
- **Genre calibration.** Marketing copy legitimately uses triads,
  fragments, contrast positioning, bold and title case. Raise the
  thresholds for M13, M16, M17 and J12 on landing pages. Lower them for
  blog and About-page prose. Epanorthosis overuse depends on genre
  (Boggia), and persuasive registers are the worst offenders.
- **Mixed authorship is the norm.** AI-edited human copy loses most
  stylometric signal (Shan et al.), so the mechanical score will miss it.
  The J-tells (genericness, quotes, tone, endings) still catch it.

---

## 6. Gaps / not verified this session
- Wikipedia sections 7-10 (citations, edit summaries) were skipped as
  irrelevant. The exact July 2026 em-dash study the page cites was not
  identified.
- Liang et al. peer-review word list (2403.07183): not opened. The
  adjective list comes from secondary coverage.
- Druck et al. 2026 (12x corrective framing): seen only as a citation in a
  search summary.
- Boggia 2607.21498: read via PsyPost, not the paper.
- slop-score's actual regexes and word lists: not opened. Worth reading
  `data/` and the not-X-but-Y patterns before reusing them.
- stop-slop SKILL.md and reference files: only the README was read.
- No study found that measures AI tells specifically in **marketing or
  landing-page copy** against a human marketing baseline. Boggia had no
  promotional baseline either. Thresholds above for marketing are my
  judgment, not measured.
- All numbers come through a summarizing fetch tool. Spot-check the key
  ones (Reinhart's table, Kobak's ratios, Russell's Table 17) against the
  PDFs before quoting them in the skill.
