# Detectors, humanizers, and the failure modes of de-AI rewriting

Research for a skill that rewrites web page copy so it reads as human-written. Compiled 2026-12-14.

Markers: **P** = read in the primary source (paper, regulation, vendor's own page). **S** = secondary (press, blog, a summary of a paper I did not open). **[unverified]** = background knowledge, not checked in this session.

Caveat on recency: several 2026 sources below are preprints, some validated only by AI annotators, and some name models I cannot independently confirm. Numbers from them are marked as such and should be treated as indicative.

---

## 1. Reliability of AI-text detectors

### 1.1 The early record: weak, biased, easily evaded

- **OpenAI withdrew its own classifier.** On a challenge set it caught 26% of AI-written text and labelled 9% of human text as AI. It was "very unreliable" below 1,000 characters. It was shut down on 20 July 2023 "due to its low rate of accuracy". **S** (TechCrunch, Tom's Hardware, quoting OpenAI's note on its January 2023 post)
  https://techcrunch.com/2023/07/25/openai-scuttles-ai-written-text-detector-over-low-rate-of-accuracy/ ; original post https://openai.com/blog/new-ai-classifier-for-indicating-ai-written-text/
- **Bias against non-native writers (Liang, Yuksekgonul, Mao, Wu, Zou 2023).** Seven detectors were near-perfect on US 8th-grade essays but flagged 61.22% of 91 TOEFL essays as AI on average. 97.8% of the TOEFL essays were flagged by at least one detector. The mechanism is low perplexity (plainer vocabulary). Prompting GPT to make the essays more lexically varied removed the bias. **P** (abstract), **S** (Stanford HAI)
  https://arxiv.org/abs/2304.02819 ; https://hai.stanford.edu/news/ai-detectors-biased-against-non-native-english-writers
  - Lesson for the skill: perplexity-style signals punish plain, simple English. Plain English is what good web copy should be. A detector score pushes the wrong way.
- **Paraphrase defeats detectors (Krishna et al., NeurIPS 2023, DIPPER).** An 11B paraphraser dropped DetectGPT from 70.3% to 4.6% detection at 1% FPR "without appreciably modifying the input semantics". It also evaded GPTZero, watermarking and OpenAI's classifier. Retrieval against a provider's own output log caught 80-97% of paraphrases, but only the API provider can run it. **P** (NeurIPS abstract)
  https://arxiv.org/abs/2303.13408
- **Recursive paraphrasing and an impossibility argument (Sadasivan et al. 2023, rev. 2025).** Recursive paraphrasing broke watermarking, neural, zero-shot and retrieval detectors on ~300-token passages, with only slight quality loss. Theory: as models get closer to human text, even the best detector approaches chance. **P** (abstract)
  https://arxiv.org/abs/2303.11156
- **RAID benchmark (Dugan et al., ACL 2024).** Over 6M generations, 11 generators, 8 domains, 11 attacks (paraphrase, synonym swap, homoglyphs, zero-width spaces, misspellings, whitespace, article deletion, etc.), 12 detectors. Headline: detectors "are easily fooled by adversarial attacks, variations in sampling strategies, repetition penalties". **P** (abstract)
  https://aclanthology.org/2024.acl-long.674 ; leaderboard https://raid-bench.xyz
  - In the 2025 COLING GenAI Detection shared task on RAID, the top teams (Pangram, Leidos) reportedly scored 99.3% without attacks and 97.7% with. **S** https://arxiv.org/abs/2501.08913
- **Turnitin's own numbers.** Document-level FPR under 1% for documents with at least 20% AI writing; about 4% at sentence level; scores under 20% get an asterisk because false positives are more frequent there and in mixed human/AI documents. **S** (2023 Turnitin blog, reported by Higher Ed Dive). Vanderbilt disabled it in 2023 on the arithmetic that 1% of 75,000 papers is ~750 false accusations. **S**
  https://www.turnitin.com/blog/understanding-false-positives-within-our-ai-writing-detection-capabilities ; https://www.highereddive.com/news/turnitin-false-positives-AI-detector/652356/
- **GPTZero no longer relies on perplexity/burstiness.** Its help page says that since autumn 2023 it moved to a deep-learning architecture. The marketing page still describes perplexity/burstiness as one layer. **S** (GPTZero pages via search)
  https://support.gptzero.me/hc/en-us/articles/15130070230551-How-do-I-interpret-burstiness-or-perplexity

### 1.2 The newer record (2025-2026): the best commercial detectors got much better on raw output

- **Jabarian & Imas (Chicago Booth / NBER WP 34223, 2025).** Compared Pangram, GPTZero, Originality.ai, RoBERTa. Pangram was the only tool that met a 0.5% FPR cap without losing accuracy; all three commercial tools stayed under 1% FPR; all lost accuracy under ~50 words; Originality.ai had 10-40% false negatives depending on model. **S** (abstract, BFI brief, Chicago Booth Review; NBER page returned 403)
  https://www.nber.org/papers/w34223 ; https://www.chicagobooth.edu/review/2025/december/do-ai-detectors-work-well-enough-trust
- **Russell, Karpinska, Iyyer (ACL 2025): frequent LLM users are excellent detectors.** 300 non-fiction articles. Majority vote of five "expert" annotators (heavy LLM users) misclassified 1 of 300 (99.3% TPR, 0% FPR). People who rarely use LLMs did poorly and were overconfident. **P**
  https://arxiv.org/abs/2501.15654
  - Detector numbers in the same study (overall TPR / FPR): Pangram-Humanizers 99.3/2.7; Pangram 98.0/2.0; GPTZero 85.3/0.7; Fast-DetectGPT 80.0/7.2; Binoculars 66.7/1.3 (40.0/0 at low-FPR threshold); RADAR 15.3/2.0. **P**
  - Under o1-Pro "humanization" (prompted with the experts' own clue guidebook): expert majority stayed at 100%; Pangram-Humanizers 96.7%, Pangram 90%, GPTZero 46.7%, Fast-DetectGPT 23.3%, Binoculars 6.7%. **P**
  - What the experts looked at (share of explanations): vocabulary 53.1%, sentence structure 35.9%, grammar/punctuation 24.8%, originality 23.7%, quotes 22.3%, clarity 19.5%. **P**
  - Humanized articles still leaked tells the guidebook did not cover (for example far more "Dr."/"Prof." titles). **P**
- **Epoch AI, July 2026.** 495 human passages (~500 words, 99 authors, blogs/fiction/science). Human FPR: Pangram 0%, GPTZero 0%, Originality.ai 3.8% (all on pre-ChatGPT writing). Basic-prompt AI almost always caught. Few-shot style-imitation AI (Claude Opus 4.8, GPT-5.5, Gemini 3.1 Pro) missed 10.1% (Pangram), 10.8% (GPTZero), 17.9% (Originality); worst cell 48% missed (Gemini scientific writing, Pangram). No humanizers or manual edits tested. **P**
  https://epoch.ai/data-insights/ai-detectors-false-negatives
- **AI editing leaves a weaker footprint than AI generation (Shan, Lee, Hao, EMNLP 2026).** Entropy and lexical diversity separate AI-generated from human text across 8 LLMs and 5 domains. AI-edited human text shows only a small rise in lexical diversity and a drop in entropy, and is much harder to tell from human writing. **P** (abstract)
  https://arxiv.org/abs/2608.27855
  - Directly relevant: the skill edits existing copy. Its output is in the regime where detectors are least informative.
- **Perplexity detectors can go below chance on 2026 rewrites.** In a matched-control preprint, Binoculars and Fast-DetectGPT scored AUROC 0.37-0.39 on AI-styled rewrites of human federal prose by 2026 models: the rewrites looked *more* human than the originals. A general decision model reached AUROC 0.864 but called 24% of human originals AI at a 0.5 threshold. **P** (preprint, AI-annotator validation only) https://arxiv.org/abs/2611.00359
  - The same paper cites ARB (Perrone & Romano 2026): Fast-DetectGPT and Binoculars catch 91-94% of directly generated text at 1% FPR but only 15-31% of human text that an LLM rewrote. **S** (cited, not opened) https://arxiv.org/abs/2607.29539
- **Critiques of Pangram's headline numbers.** Critics argue the published FPRs count only fully mislabelled excerpts and that errors may cluster on unusual writers. **S** (opinion pieces)
  https://www.lesswrong.com/posts/qEjSaKxxLrpeHfiZG/we-underestimate-the-weaknesses-of-pangram ; https://buttondown.com/maiht3k/archive/pangram-is-not-an-oracle/ ; vendor's own list https://www.pangram.com/blog/third-party-pangram-evals
- **Wikipedia's editors' guide** advises against relying on GPTZero or Pangram alone: they "perform better than random chance" but "have non-trivial error rates", and spacing or markup changes affect them. **P**
  https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing

### 1.3 Verdict on the expected conclusion

**Confirmed, with one nuance.**

1. Aim at what human readers notice. The best evidence for this is that skilled human readers (Russell et al.) beat most detectors and stayed robust to paraphrase and humanization. They judge vocabulary, structure, originality, quotes and clarity, and those are things a rewrite can actually improve.
2. Don't run detectors or use them as the score:
   - Older and zero-shot detectors (perplexity, Binoculars, DetectGPT) are unreliable, biased against plain English, and fall apart after light editing. Optimising against them rewards the wrong thing: rarer words and odd syntax.
   - Strong commercial detectors (Pangram, GPTZero) are now accurate on raw output. That doesn't make them a useful score for this skill, for four reasons:
     - (a) A detector score is not a quality score. Humanizer tools that top evasion leaderboards damage the meaning (section 2).
     - (b) The skill's output is AI-edited human copy, where detection is weakest and least meaningful (Shan et al.).
     - (c) Many web pages are short, and accuracy drops sharply under ~50 words and is unreliable under ~1,000 characters.
     - (d) Optimising against a detector is the use case the FTC and the detector vendors treat as evasion. That is a poor look for a copy tool.
3. The nuance: "detectors don't work" is no longer true for the best ones on unedited output, so the skill shouldn't claim it. The honest framing is that **a detector answers "was a model involved?", not "is this good copy a person would trust?"** Only the second question matters to the user.

---

## 2. What humanizer tools do, and the damage

- **DAMAGE (Masrour, Emi, Spero (Pangram), GenAIDetect 2025): a manual audit of 19 humanizers.** **P** https://arxiv.org/abs/2501.03437
  - Methods: synonym substitution (rule-based tools), free rewriting (LLM-based tools, "more weakly grounded in the original text"), sentence splitting, register shifts.
  - Damage observed:
    - Undetectable AI: "Poorly written text at an elementary school level. Introduces typos."
    - HumanizeAI.io: hallucinated citations, runs of "??????", punctuation errors.
    - Humbot: "uninterpretable" sentences.
    - Ghost AI: chops everything into single-clause sentences.
    - Surfer SEO and WriteHuman: drop the text to middle- or elementary-school level.
    - BypassGPT and Twixify: words used in the wrong context.
    - Stealthwriter: about one grammar or capitalisation error per paragraph.
    - Semihuman: adds personal pronouns not in the source, which fabricates a first-person voice.
    - QuillBot: "flowery", "slightly imprecise" vocabulary.
    - StealthGPT and Grammarly: rated good quality.
  - The lowest tier "often distorted the meaning of the text".
  - Note: the authors are from a detector vendor.
- **Fact-fidelity audit (Wang, Zhu, Chen, arXiv Oct 2026).** All 11 commercial humanizers on a public leaderboard changed or dropped at least one number, date, name or quoted span in 35-65% of documents (StealthGPT 55%, Undetectable 55%, WriteHuman 65%). Counting only numbers and names, 10 of 11 still altered at least one in 20% or more of documents. Quoted spans were almost always reworded. Better evasion did not mean better or worse fidelity (Spearman -0.46, CI crosses 0). One example rewrote "rest 2-3 days before the event" as "take it easy the day before". **P** (preprint; checker validated by AI annotators only)
  https://arxiv.org/abs/2611.00359
- **Leaderboards score the wrong thing.** Public humanizer leaderboards rank by detector evasion plus embedding similarity. Embedding similarity can't see a changed number or a misquote. **P** (same paper)
- **Copyleaks tests of Undetectable.ai** found changed or omitted facts (Nov 2023), then fewer fact errors but grammar and structure errors (Jan 2024). **S**, from a competitor https://copyleaks.com/blog/undetectable-ai-tools-are-they-worth-it
- **Informal reviews.** StealthGPT is "detector-first, meaning takes the hit" (it implied a product feature that didn't exist), and Undetectable "flattened the voice". **S** (blogs, low weight)
  https://www.straight.com/advisor/best-ai-humanizer/ ; https://samreyes3.substack.com/p/i-tested-6-humanize-ai-tools
- **Detector-guided paraphrasing (Cheng et al., NeurIPS 2025)** cut TPR@1%FPR by 87.88% on average, with "mostly a slight degradation in text quality". Plain paraphrasing *raised* detection on RADAR (+8.57%) and Fast-DetectGPT (+15.03%). **P** (abstract) https://arxiv.org/abs/2506.07001
  - Lesson: tools that beat detectors do it by optimising against a detector, not by writing better.
- **RAID's attack list is the humanizer playbook:** homoglyphs, zero-width spaces, misspellings, whitespace, article deletion, synonym swaps. **P**
  - Every one of these harms real readers. Homoglyphs and zero-width characters also break screen readers, search, and copy-paste [unverified for accessibility specifics].

**Bottom line for the skill:** never copy humanizer techniques. Banned outright: synonym swapping for its own sake, injected typos or grammar errors, invisible or lookalike characters, lowering the reading level as a disguise, and adding first-person voice or details that weren't in the source.

---

## 3. Failure modes of over-correcting

### 3.1 Evidence that suppressing one tic produces another

- **Wikipedia's guide warns against using its own list as a fix-list.** "Please do not merely treat these signs as the problems to be fixed; that could just make detection harder." It says the signs are "only potential signs of a problem, not the problem itself". **P**
- **Em-dash suppression produced a new tell.** Wikipedia now lists em-dash overuse as a *historical* indicator (2022 to September 2026) because newer models were "hard coded to not use em dashes at all". It says the unintended side effect is that other punctuation was suppressed too, so heavier use of commas and periods became its own sign. It also notes LLMs put em dashes where humans would use "commas, parentheses, colons, or (misused) hyphens". **P** (fetched via summariser; wording should be re-checked on the page)
- **Its "Ineffective indicators" section** lists things that are *not* evidence: perfect grammar, mixed registers, "bland" or "formal" prose in general, and transition words in isolation. It adds that false accusations drive away new editors. **P**
  - Lesson: don't "fix" good grammar or formal-but-clear prose.
- **Prohibition only partly works and is model-dependent ("The Last Fingerprint", arXiv 2603.27006).** **P** (preprint) https://arxiv.org/html/2603.27006v1
  - GPT-4.1 em dashes per 1,000 words: 11.51 unconstrained, 8.20 with markdown suppressed, 3.86 even when explicitly told not to use them.
  - Long-form GPT-4.1: 14.03, and still 6.97 under prohibition.
  - Claude Opus 4.6 dropped to 0. Llama models use none at all.
  - The paper does not measure what replaced them.
- **Tells churn between versions ("whack-a-mole").** **P** (vendor research, SEO agency; Claude used as one evaluator) https://graphite.io/research/ai-tells
  - Graphite (Sept 2026) found 12,877 tells across 9 models. 65% are unique to one model family, and 55-72% differ between the last two versions of the same family.
  - Famous tells ("delve", "crucial", formulaic closes) fell 41-86%, but overall divergence from human word distributions did not shrink for GPT or Gemini.
  - Corrective framing ("not simply" 157x, "rather than merely" 160x, "is not just a _ it is" 153x, "matters because" 357x) keeps rising in GPT versions.
  - Implication: a fixed ban-list goes stale in months. The skill needs principles plus a list it can update, not a frozen list.
- **Antislop (Paech et al., ICLR 2026).** **P** (abstract) https://arxiv.org/abs/2510.15061
  - Some slop patterns appear over 1,000x more often in LLM output than in human text.
  - Naive token banning "becomes unusable at just 2,000" patterns; their backtracking sampler handles 8,000+.
  - DPO-based suppression "suffers significant degradation in writing quality and lexical diversity".
  - Takeaway: crude suppression costs quality. You have to change the construction, not delete the string.
- **Masked variants and "malicious compliance".** Practitioner write-ups report:
  - Ban the em dash and you get ", and", a semicolon, or a colon reveal.
  - Ban "not X but Y" and you get "This isn't about X. It's about Y.", "X is a symptom. Y is the cause.", or "The real story is Y."
  - Clusters matter more than single marks.
  **S** (practitioner blogs and skill repos, low weight but consistent)
  https://robotsatemyhomework.substack.com/p/ai-writing-patterns ; https://github.com/exmergo/skill-no-em-dashes/blob/main/AGENTS.md ; https://matthewvollmer.substack.com/p/i-asked-the-machine-to-tell-on-itself
- **Anthropic's prompting guidance.** "Tell Claude what to do instead of what not to do", for example "Your response should be composed of smoothly flowing prose paragraphs" instead of "Do not use markdown". It also says to match the prompt's own style to the output you want. **P**
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
  - For the skill: describe the target voice positively, and keep the skill's own instructions free of the tics it wants removed.
- **Prompting doesn't reliably fix rhythm.** "Burstiness Was Measured Wrong, and Prompting Cannot Aim It" (NeurIPS 2026 workshop): **P** (abstract) https://neurips.cc/virtual/2026/164820
  - 8 of 9 models write significantly flatter sentence rhythm than human articles.
  - Asking for varied rhythm closes the gap for only some models; one overshoots.
  - Few-shot examples of typical human news prose made output *flatter*.
  - Implication: verify rhythm with a script after rewriting. Don't trust the instruction.

### 3.2 Legitimate structures that a crude rule would destroy

- **Rule of three / tricolon and parallelism** are classical rhetorical devices (Aristotle, Cicero; "veni, vidi, vici") and standard in persuasive copy [unverified as a sourced claim; well-established rhetoric]. The tell is the *reflexive* triplet: every list exactly three items long, the three items near-synonyms, used to pad a weak point. Russell et al.'s experts flag "lists grouped in threes" as one signal among many (**P**). Wikipedia says LLMs use it "to make superficial analyses appear more comprehensive" (**P**).
  - Rule: keep a triplet when the three items are distinct and concrete. Cut it when one item is filler.
- **Contrast framing ("not X but Y")** is legitimate positioning: StoryBrand-style copy and competitive differentiation use it on purpose [unverified]. The tell is density and the straw man (denying a claim nobody made). Graphite measures it at 100-360x human rates (**P**).
  - Rule: allow at most one deliberate contrast per section, and only if X is a belief the reader actually holds.
- **Em dashes:** humans in published essays and web articles average about 3.1-3.2 per 1,000 words, with a range of 0.33-17 across writers (**P**, see section 4). Zero is not a human target. Professional writers are the heavy users.
- **Formal register and correct grammar** are not tells (Wikipedia "ineffective indicators", **P**).
- **Exclamation marks:** human web articles use 2.81 per 1,000 words against about 0.02 for current models (Graphite, **P**). This is not a reason to inject exclamation marks. Doing that is exactly the "replace one tic with another" trap.

### 3.3 Fabricating specifics to sound human: the most dangerous trap

- Russell et al.'s experts read "specific dates, figures, and verifiable details", "unique, context-specific names" and conversational quotes as *human* signals, and vague claims as *AI* signals. **P**
  - A rewriter told to "be specific" will be tempted to invent the number, the customer name, the quote, or the founder anecdote.
- Humanizers already do this: DAMAGE found invented citations and added personal pronouns; the fact audit found changed numbers and reworded quotes. **P**
- The FTC's Rytr complaint (2024) described an AI tool generating reviews "with specific, often material details" that had nothing to do with the user's input. **S** (FTC press release via search) https://www.ftc.gov/news-events/news/press-releases/2024/12/ftc-approves-final-order-against-rytr-seller-ai-testimonial-review-service-providing-subscribers
  - The order was set aside in December 2025 (the FTC found the complaint did not support a Section 5 violation by the *tool vendor*). That does not change the rule for businesses that publish fake reviews. **S**
- **Rule:** specificity may only come from the source page, the client's materials, or an explicit placeholder like `[CUSTOMER QUOTE: needs real source]` that the operator must fill in.

### 3.4 Other traps (reasoned, not studied)

- **Flattening voice.** Humanizers "flatten the voice" (**S**). An over-zealous de-AI pass can strip a founder's real quirks along with the AI tics. When the source is human-written, keep its idiosyncrasies. Shan et al. show human-written and AI-edited text are hard to tell apart, so it's the AI-*generated* sections that need the most work. [unverified as applied rule]
- **Dumbing down.** Several humanizers lower the reading level to evade detection (DAMAGE, **P**). Plain language is good; elementary-school prose for a B2B buyer is not.
- **Fragment and "punchy" overuse.** Swapping long uniform sentences for strings of fragments ("Simple. Fast. Yours.") is itself a recognisable LLM marketing tic [unverified].
- **Inserted imperfection.** Never add typos, faked casualness, or filler words ("just", "really") to signal humanity. Russell's experts list filler words as a human signal, which is exactly why a model would overuse them. **P** (signal list); trap is inference.

---

## 4. Cheap, measurable signals with human baselines

Rule zero for any script: **compute on prose only.** Strip nav, buttons, headings, list items, form labels and footers first. Markdown and list scaffolding "manufactures dispersion" (Lanzo & Angelo, **P**). Also report sample size, and don't score below a minimum.

| Signal | Human baseline | LLM figure | Source | Use |
|---|---|---|---|---|
| Sentence-length SD (words) | 16.96 (10k pre-2023 web articles) | 5.83-8.40 (latest GPT/Claude/Gemini) | Graphite 2026 **P** (vendor study) | Flag flat rhythm. Absolute SD depends on genre and length; prefer CV. |
| Sentence-length CV (SD/mean) | ~0.78 (French presidential speeches) | ~0.50 (ChatGPT speeches) | arXiv 2411.18382 **S** (one corpus) | Main rhythm metric. |
| Burstiness B_n (Kim-Jo corrected Goh-Barabási on sentence boundaries) | higher | median paired gap 0.05-0.13 lower in 8/9 models | Lanzo & Angelo NeurIPS-W 2026 **P** (abstract) | Better-founded alternative to CV; needs more sentences. |
| Em dashes per 1,000 words | 3.13 (web articles); 3.23 mean, 0.33-17.12 range (8 published essays) | older GPT 4.1: 10-14; GPT-4o ~4; 2026 models 0.01-2.9 | Graphite **P**; Last Fingerprint **P** | Only flag high density in clusters; never target 0. Weak signal for current models. |
| Em-dash share of docs (science) | 4.2% of medRxiv Discussions pre-ChatGPT | 11.6% post; 20.3% in 2025 | Czuma 2026 preprint **P** | Population trend only; "not a per-paper detector". |
| Em dashes per 1,000 tokens (fiction, GPT-4o) | 0-3.2 human authors | 2.9-12.5 GPT originals; up to 27 in translations | Resende & Castilho, StyGenAI 2026 **P** (tiny corpus) | Supports "high density = flag". |
| Exclamation marks per 1,000 words | 2.81 | ~0.02 | Graphite **P** | Report only. Do not inject. |
| Mean word length (chars) | 4.9 | 5.2-5.7 | Graphite **P** | Cheap proxy for over-lexicalised copy. |
| Lexical diversity (MTLD / MATTR) | lower | **higher** for AI (MATTR 0.808 vs 0.742 in EN fiction) | Graphite **P**; Resende & Castilho **P**; Shan et al. **P** | Do NOT treat low TTR as AI. Very high diversity plus rare words means overwritten. Not a target. |
| Lexical density (content-word share) | 0.474 (EN fiction) | 0.549 | Resende & Castilho **P** | Main *editing* signal per Shan et al.; weak alone. |
| Present participial clauses | 1x | 2-5x human rate | Reinhart et al., PNAS 2025 **S/P** (abstract and CMU release) | Regex proxy: ", [verb]ing" clause after a main clause. |
| Nominalisations | 1x | 1.5-2x | Reinhart et al. **S/P** | Regex proxy: -tion/-ment/-ness/-ity density. |
| Marker words/phrases | baseline ~0 for many | individual words 10-28x (delves r=28, underscores 13.8, showcasing 10.7) in PubMed; phrases 100-360x (Graphite) | Kobak et al., Sci. Adv. 2025 **P** (abstract/snippet); Graphite **P** | Count per 1,000 words with an updatable list. |
| Corrective framing ("not just", "not simply", "rather than merely", "isn't about X, it's about Y") | rare | 100-160x | Graphite **P** | Flag density over about 1 per 300 words [threshold unverified]. |
| Paragraph-length uniformity | no baseline found | experts cite "uniform formatting and paragraph lengths" | Russell et al. **P** (qualitative) | CV of paragraph word counts; threshold [unverified]. |
| Same-word sentence openers | no baseline found | stylised AI prose opens "most sentences with a connective" | GoHumanize prompt in 2611.00359 **P** (describes stereotype, not a measurement) | Flag any opener over 20% of sentences in a section [unverified]. |
| Bullet/list density, bold lead-ins | no numeric baseline found | experts cite "bold list headers followed by colons" | Russell et al. **P** | Count bold-colon list items; flag runs [unverified threshold]. |

Size limits: detector accuracy collapses under ~50 words (Jabarian & Imas, **S**) and OpenAI's classifier was unreliable under 1,000 characters (**S**). For rhythm metrics, I recommend at least 12-15 prose sentences per measured block [unverified, a statistical judgment call]. Below that, report "too short to measure".

Composite use: no single signal is evidence (Wikipedia, Czuma, Resende & Castilho all say so explicitly, **P**). Score **clusters per paragraph or section**, and use them to point a human or the rewriter at passages. Don't use them as a pass/fail grade.

---

## 5. Ethics and legal lines

### 5.1 US: FTC Rule on Consumer Reviews and Testimonials (16 CFR Part 465)

- Announced 14 Aug 2024, published 22 Aug 2024 (89 FR), fully effective 21 Oct 2024. **P/S** https://www.govinfo.gov/content/pkg/FR-2024-08-22/html/2024-18519.htm
- §465.2(a) bars a business from writing, creating or selling consumer reviews, consumer testimonials or celebrity testimonials that materially misrepresent that the reviewer exists, that they used or had experience with the product, or what that experience was. §465.2(b) covers disseminating such testimonials when the business knew or should have known. **P** (Cornell LII) https://www.law.cornell.edu/cfr/text/16/465.2
- FTC press release: covers reviews "by someone who does not exist, such as AI-generated fake reviews", or by people without actual experience. The preamble says "AI-generated reviews are covered by the final rule". Knowing violators face civil penalties per violation. **P** https://www.ftc.gov/news-events/news/press-releases/2024/08/federal-trade-commission-announces-final-rule-banning-fake-reviews-testimonials
  - The per-violation maximum is inflation-adjusted annually; it was about $53,000 in 2025 [unverified].
- Related: insider reviews need clear disclosure (§465.5, **S**). The FTC Endorsement Guides (16 CFR Part 255) require that endorsements reflect honest opinions and actual experience, and that results claims be typical or qualified [unverified in this session]. Under FTC Act §5, objective claims such as statistics and "#1" claims need substantiation before publication [unverified in this session].
- FTC warning letters on AI consumer reviews (Dec 2025) are reported by DLA Piper. **S** https://www.dlapiper.com/en-be/insights/publications/2025/12/ftc-warning-letters-ai-consumer-reviews

### 5.2 EU: AI Act Article 50 and the Commission guidelines

- **Art. 50(2)** puts the duty to mark output in a machine-readable form on *providers* of generative systems, not on a copywriter. The AI Omnibus reportedly moves this to 2 Dec 2026, but formal adoption was pending as of mid-2026. **P** (Article text) / **S** (Omnibus timing)
  https://artificialintelligenceact.eu/article/50/ ; https://gtlaw.com/en/insights/2026/6/deepfakes-chatbots-ai-generated-text-european-commission-details-transparency-obligations-under-the-ai-act
- **Art. 50(4), second subparagraph**: deployers who publish AI-generated or AI-manipulated text "with the purpose of informing the public on matters of public interest" must disclose it. This does not apply where the text "has undergone a process of human review or editorial control" and someone "holds editorial responsibility". Applies from 2 Aug 2026. **P**
- **Commission guidelines, C(2026) 5054 final, 20 July 2026** (approval of the draft communication; read via a third-party PDF host): **P**
  - Out of scope, explicitly: "AI-manipulated text that is part of a company's advertisement or product descriptions (not including any claims related to e.g. health, consumer safety or sustainability)."
  - In scope, by example: AI-manipulated investor-information reports on a listed company's site; a lifestyle article on diets and disease.
  - Human review means "deliberate examination of the substance" by someone with relevant knowledge; "Fact-checking the accuracy of the content is a minimum requirement." Spell-checks, automated review, or "cursory editorial approval" do not count (para 135).
  - Para 136: AI changes made *after* editorial sign-off void the exception.
  - A company that merely commissions an agency, without controlling its AI use, is not the deployer (para 16).
  - Source PDF: https://www.dirittobancario.it/wp-content/uploads/2026/07/Guidelines-European-Commission-20-July-2026.pdf ; Commission page https://digital-strategy.ec.europa.eu/policies/guidelines-transparency-ai-generated-content
- **Answer to the brief's question:** ordinary marketing copy (landing pages, product descriptions) that a human edits is **outside** Art. 50(4) and needs no AI label under the AI Act. Disclosure may still apply when:
  - the page makes health, consumer-safety or sustainability claims;
  - the page is investor or other public-interest content.
  In those cases the human must review the substance and fact-check *after* the skill's last edit.
- EU consumer law separately bans fake reviews and undisclosed paid endorsements (Unfair Commercial Practices Directive, amended by Directive 2019/2161, Annex I points 23b-23c) [unverified in this session].

### 5.3 Red lines for the skill

1. Never invent testimonials, reviews, customer names, quotes, case studies, logos or "trusted by" counts.
2. Never invent statistics, percentages, ratings, awards, rankings or dates. A number in the output must be in the input, and keep its unit and its referent.
3. Never invent first-person anecdotes ("When I started this company...") or add a first-person voice the source didn't have.
4. Never reword text inside quotation marks, or attributed statements. Humanizers reword quotes in most documents (**P**, 2611.00359).
5. Never use evasion techniques: homoglyphs, zero-width characters, injected typos, synonym spinning.
6. Where the copy needs proof that doesn't exist, leave a visible placeholder for the operator. Never write plausible filler.
7. Run a fact-diff after every rewrite: numbers, names, quoted spans, claims, and the guarantees, prices and limits in the source. Any change should block the rewrite or be flagged for review.
8. For health, safety, sustainability, financial or investor claims, tell the operator that a qualified human must review the final text after the last AI edit (EU para 136; FTC substantiation).

---

## 6. Synthesis

### 6.1 Recommended metrics and thresholds

Use these only to point at passages and to check a rewrite against its source. Never use them as a "human score", and never show a detector percentage.

| Metric (prose only) | Flag when | Target after rewrite | Confidence |
|---|---|---|---|
| Sentence-length CV, per section with at least 12 sentences | < 0.45 | >= 0.55, moving toward the source's own CV if it was human | Medium (direction well supported; cut-offs from one corpus plus the Graphite SD gap) |
| Sentence-length SD (words) | < 8 | > 10 | Low-medium (Graphite web baseline 17 vs 6-8.4; genre-dependent) |
| Corrective-framing constructions per 1,000 words (count masked variants too) | > 3, or 2 in one paragraph | <= 1 per section, and only against a belief the reader really holds | Medium (100-160x ratios) / threshold unverified |
| Marker words/phrases per 1,000 words (updatable list from Kobak, Russell Table 12, Graphite) | > 4, or any cluster of 3 in a paragraph | Near 0 for the strongest markers. Don't swap in synonyms; rewrite the claim. | Medium on direction, low on number |
| Em dashes per 1,000 words | > 8, or 2 or more in one sentence or paragraph | 0-5 is fine. Don't drive to 0 and don't swap in semicolons or colons. | Medium for older-model output; low for 2026 models |
| Mean word length (chars) | > 5.3 | Toward 4.9 | Low-medium (single vendor study) |
| Participial-clause and nominalisation density | > 1.5x the source page (or a house baseline) | Back to the source | Medium (PNAS direction); proxies are crude |
| Paragraph-length CV | < 0.25 across 4 or more paragraphs | Varied | Low (qualitative support only) |
| Same opener share | > 20% of sentences in a section | < 15% | Low (unverified) |
| Triplets per section | 3-item lists in > 50% of a section's lists, or 2 in a row | Keep distinct, concrete triplets; cut filler items | Low-medium |
| Exclamation marks, MTLD/TTR | report only | **No target.** Don't inject exclamation marks; high TTR is an AI trait, not a human one. | Medium (that they're bad targets) |
| **Fact-diff** (numbers, units, names, quoted spans, prices, guarantees) | any change | 0 changes | High (the most important check) |

### 6.2 Over-correction traps the skill must guard against

1. Swapping punctuation for punctuation: em dash to semicolon, colon reveal, or ", and". Rewrite the sentence instead. Wikipedia already lists over-regular commas and periods as a new tell.
2. Masked variants of corrective framing: "X. Not Y.", "This isn't about X. It's about Y.", "The real story is Y.", "X is a symptom; Y is the cause."
3. Synonym-swapping marker words ("delve" to "dig into", "crucial" to "vital") while keeping the hollow claim.
4. Killing all triplets and parallelism, including legitimate rhetoric. The fault is reflexive padding, not the number three.
5. Driving em dashes, formality or transitions to zero. Humans average about 3 em dashes per 1,000 words; perfect grammar and formal prose are not tells.
6. Fabricating specifics (numbers, names, quotes, anecdotes, first-person voice) to look "human". This is the worst trap and a legal one.
7. Injecting imperfection: typos, filler words, fake casualness, exclamation marks, slang.
8. Dumbing down the reading level, or turning everything into fragments.
9. Flattening a real human voice that was already there. Edit the AI-generated sections hardest and leave human quirks alone.
10. Trusting the instruction instead of checking: rhythm prompts often don't land (and few-shot examples made output flatter), and em-dash bans leak (GPT-4.1 still used 3.9 per 1,000 words after being told not to). Re-measure after rewriting.
11. Freezing a ban-list. Tells churn 55-72% between model versions. Keep the list in a data file that can be updated, and base it on principles (hollow claim, straw-man contrast, reflexive structure).
12. Writing the skill's own prompt in the style it wants removed. Anthropic says the prompt's style bleeds into the output. Describe the target voice positively.
13. Rewording quoted or attributed text, legal copy, prices, or guarantees.
14. Using a detector score as the goal, or advertising the output as "undetectable".

### 6.3 Legal and ethical red lines (short form)

- No fabricated reviews, testimonials, endorsements, customer quotes, case studies or "as seen in" claims (FTC 16 CFR 465.2; EU UCPD [unverified]).
- No new statistics or objective claims that aren't in the source (FTC §5 substantiation [unverified]).
- No invented first-person anecdotes or founder stories.
- No changes to quoted or attributed speech.
- No evasion tricks (homoglyphs, zero-width characters, typos).
- EU: plain marketing copy is outside Art. 50(4). Health, safety, sustainability, investor or public-interest text needs substantive human review and fact-checking *after* the final AI edit, or an AI disclosure (Guidelines paras 131-136).
- Frame the skill as "better copy a person would trust", not "undetectable".

### 6.4 Open gaps

- No good human baseline found for paragraph-length CV, same-opener share, or bullet density on marketing pages. Consider building one from a sample of pre-2023 landing pages (Wayback Machine) before fixing thresholds.
- The 2026 sources (Graphite, Last Fingerprint, the fact audit, the burstiness workshop paper) are vendor studies or preprints. Their figures fit together, but none is peer-reviewed at scale.
- Wikipedia's "historical em dash" wording came through a summariser; re-read the live page before quoting it.
