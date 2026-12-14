#!/usr/bin/env python3
"""Measure, brief, review, gate and tally for /voice. Standard library only.

  voice.py scan     --run RUN [--allow em-dash,title-case,contrast,triads]   page.json -> scan.json
  voice.py brief    --run RUN --rubric RUBRIC --context CONTEXT              -> RUN/reader/
  voice.py review   --run RUN --reply REPLY --rubric RUBRIC                  -> review.json
  voice.py variants --run RUN --file VARIANTS [--sell] [--allow ...]         -> RUN/judge/, variants-key.json
  voice.py tally    --run RUN --scores SCORES                                -> winners.json
  voice.py compare  --before REVIEW --after REVIEW
  voice.py site     --run SITE                                               -> site.json
  voice.py lint     --text TEXT [--placeholders-ok] [--allow ...]

page.json comes from ../../pitch/scripts/capture.mjs. The page text, readability, number checks and the tally are
pitch's own, imported from ../../pitch/scripts/pitch.py, so the two skills read pages the same way.

The scan finds leads, not verdicts: a reader agent confirms or dismisses each one. Thresholds follow
references/research/detectors.md, section 6.1, and most are low or medium confidence.
"""

import argparse
import json
import random
import re
import shutil
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "pitch" / "scripts"))
import pitch as P  # noqa: E402

LENSES = ["tells", "shape", "specific", "voice", "sell"]
SLOT_LIMITS = {"headline": 12, "subhead": 30, "cta": 5, "body": None, "list": None}
SLOT_LENSES = {"headline": ["human", "specific", "voice", "sell"], "subhead": ["human", "specific", "voice", "sell"],
               "cta": ["human", "voice", "sell"], "body": ["human", "specific", "voice"], "list": ["human", "specific", "voice"]}
ALLOWABLE = {"em-dash", "title-case", "contrast", "triads"}
TELLS = json.loads((HERE / "tells.json").read_text())
EMOJI = re.compile("^[\U0001F300-\U0001FAFF\U0001F000-\U0001F2FF☀-➿⭐✅✔✨]")
# Thresholds: flag when a page measure crosses these (detectors.md 6.1).
RATE_LIMITS = {"tells.vocab": 4, "tells.constructions": 3, "tells.formula": 2}
# Rhythm needs a big enough sample: on a short page a few sentences swing it. Sentence-length SD is reported but never
# flagged, since short web sentences make it small even when the rhythm varies.
MIN_SENTENCES, MIN_CV = 20, 0.45
MIN_PARAGRAPHS, MIN_PARA_CV = 6, 0.25
MAX_EM_DASH, MAX_OPENER, MAX_WORD_LEN = 8, 0.2, 5.3
# Per-1,000-word rates swing on a short page: two dashes in 200 words is 10 per 1,000. Below this, rates aren't flagged.
MIN_RATE_WORDS = 400
MAX_GRADE = 9
CUT = "(cut: delete this passage)"


# --- lint one text -----------------------------------------------------------------------------------------------

def word_res(kind):
    return [re.compile(rf"(?<![\w-])(?:{w})(?![\w-])", re.I) for w in TELLS["words"][kind]]


STRONG, WEAK = word_res("strong"), word_res("weak")
OK = [re.compile(o, re.I) for o in TELLS["ok"]]
PATTERNS = [{**p, "re": re.compile(p["re"], re.I | re.M)} for p in TELLS["patterns"]]


def ok_spans(text):
    return [m.span() for o in OK for m in o.finditer(text)]


def lint(text, allow=frozenset(), placeholders_ok=False):
    """Tells in one piece of copy: [{check, label, text}]. Weak words come back with check tells.vocab-weak."""
    if placeholders_ok:
        text = re.sub(r"\[[^\]]*\]", "", text)
    spared = ok_spans(text)
    inside = lambda m: any(a <= m.start() and m.end() <= b for a, b in spared)  # noqa: E731
    hits = []
    for kind, res in (("tells.vocab", STRONG), ("tells.vocab-weak", WEAK)):
        hits += [{"check": kind, "label": m.group(0).lower(), "text": m.group(0)} for r in res for m in r.finditer(text) if not inside(m)]
    for p in PATTERNS:
        if p.get("allow") in allow or (placeholders_ok and p["label"] == "placeholder"):
            continue
        hits += [{"check": p["check"], "label": p["label"], "text": m.group(0).lstrip(".!? \n").strip()} for m in p["re"].finditer(text)]
    if "em-dash" not in allow:
        hits += [{"check": "shape.punctuation", "label": "2+ dashes in one sentence", "text": s}
                 for s in P.sentences_of(text) if len(re.findall(r"—| – ", s)) >= 2]
    return hits


# --- scan a page -------------------------------------------------------------------------------------------------

def layout_of(page):
    return page["widths"][P.widths_of(page)[-1]]["layout"]


def kind_of(block):
    return "heading" if block["kind"] == "heading" else ("li" if block["tag"] == "li" else "text")


def cv(values):
    return round(statistics.pstdev(values) / statistics.mean(values), 2) if values and statistics.mean(values) else None


def per_1k(n, words):
    return round(1000 * n / words, 1) if words else 0.0


def structure_hits(blocks, allow):
    """Shape tells that need more than one block: inline-header lists, emoji lists, matching card grids,
    stacked fragments, triads and mixed heading case."""
    hits, by_section = [], defaultdict(list)
    for b in blocks:
        by_section[b["section"]].append(b)
    for k, sec in by_section.items():
        sec.sort(key=lambda b: (b["y"], b["x"]))
        labelled = [b for b in sec if b["tag"] == "li" and re.match(r"^[A-Z][^.:!?]{1,40}:\s+\S", b["text"])]
        if len(labelled) >= 3:
            hits.append({"check": "shape.lists", "label": "inline-header list", "text": labelled[0]["text"][:80], "section": k})
        emoji = [b for b in sec if EMOJI.match(b["text"])]
        if len(emoji) >= 3:
            hits.append({"check": "shape.lists", "label": "emoji-led items", "text": emoji[0]["text"][:80], "section": k})
        hits += card_grid(sec, k)
    fragments = re.compile(r"(?:^|(?<=[.!?] ))(?:[A-Z][\w'’-]*(?: [\w'’-]+)?[.!](?: |$)){3,}")
    for b in blocks:
        hits += [{"check": "shape.lists", "label": "stacked fragments", "text": m.group(0).strip(), "section": b["section"]}
                 for m in fragments.finditer(b["text"])]
    if "triads" not in allow:
        short = [b for b in blocks if len(P.words_of(b["text"])) <= 25]
        triad = re.compile(r"\b[\w'’-]+(?: [\w'’-]+)?, [\w'’-]+(?: [\w'’-]+)?,? (?:and|&) [\w'’-]+(?: [\w'’-]+)?\b")
        found = [(b, m.group(0)) for b in short for m in triad.finditer(b["text"])]
        if len(found) >= 3:
            hits += [{"check": "shape.lists", "label": "triad", "text": t, "section": b["section"]} for b, t in found]
    if "title-case" not in allow:
        heads = [b for b in blocks if b["kind"] == "heading" and (b["level"] or 9) >= 2 and len(P.words_of(b["text"])) >= 3]
        title = [b for b in heads if is_title_case(b["text"])]
        if title and len(title) < len(heads):
            hits.append({"check": "shape.sections", "label": "mixed heading case", "text": title[0]["text"], "section": title[0]["section"]})
    return hits


def is_title_case(text):
    """Two or more words of four letters or more after the first, all capitalised. One capitalised word is usually
    a name ("Come and see Margaret")."""
    long_words = [w for w in P.words_of(text)[1:] if len(w) >= 4 and w[0].isalpha()]
    return len(long_words) >= 2 and all(w[0].isupper() for w in long_words)


def card_grid(sec, k):
    """Three or more same-level headings in one section, each with a short blurb under it of about the same length.
    The blurb is the nearest text block below the heading that overlaps it sideways, so cards side by side count."""
    heads = [b for b in sec if b["kind"] == "heading" and (b["level"] or 0) >= 3] or [b for b in sec if b["kind"] == "heading" and b["level"] == 2]
    if len(heads) < 3 or len({b["level"] for b in heads}) != 1:
        return []
    texts = [b for b in sec if b["kind"] == "text"]
    blurbs = []
    for h in heads:
        below = [b for b in texts if b["y"] > h["y"] and b["x"] < h["x"] + h["w"] and b["x"] + b["w"] > h["x"]]
        if not below:
            return []
        blurbs.append(len(P.words_of(min(below, key=lambda b: b["y"])["text"])))
    if max(blurbs) <= 40 and (cv(blurbs) or 0) < 0.3:
        return [{"check": "shape.sections", "label": "matching card grid", "text": " / ".join(h["text"] for h in heads)[:120], "section": k}]
    return []


def ngrams(text, n):
    w = [x.lower() for x in P.words_of(text)]
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def metrics(blocks):
    prose = [b["text"] for b in blocks if kind_of(b) == "text" and len(P.words_of(b["text"])) >= 8]
    sentences = [s for t in prose for s in P.sentences_of(t)]
    lengths = [len(P.words_of(s)) for s in sentences]
    words = [w for t in prose for w in P.words_of(t) if w[0].isalpha()]
    all_text = " ".join(b["text"] for b in blocks)
    total = len(P.words_of(all_text))
    openers = [P.words_of(s)[0].lower() for s in sentences]
    top = max(set(openers), key=openers.count) if openers else None
    return {
        "words": total,
        "prose_sentences": len(sentences),
        "sentence_cv": cv(lengths) if len(lengths) >= MIN_SENTENCES else None,
        "sentence_sd": round(statistics.pstdev(lengths), 1) if len(lengths) >= MIN_SENTENCES else None,
        "paragraph_cv": cv([len(P.words_of(t)) for t in prose]) if len(prose) >= MIN_PARAGRAPHS else None,
        "em_dash_per_1k": per_1k(len(re.findall(r"—| – ", all_text)), total),
        "exclamation_per_1k": per_1k(all_text.count("!"), total),
        "mean_word_length": round(sum(map(len, words)) / len(words), 2) if words else None,
        "top_opener": {"word": top, "share": round(openers.count(top) / len(openers), 2)} if len(openers) >= 10 else None,
        "grade": (P.readability(prose) or {}).get("grade"),
    }


def page_flags(m, rates, counts, hits, allow):
    """Page-level measures past their thresholds, each with the number and the limit, so the reader can weigh it.
    A rate needs 2 hits or more and a page of MIN_RATE_WORDS: on a short page one or two hits are over any limit."""
    flags = []
    long_enough = m["words"] >= MIN_RATE_WORDS
    for check, limit in RATE_LIMITS.items():
        if long_enough and rates.get(check, 0) > limit and counts.get(check, 0) >= 2:
            flags.append({"check": check, "why": f"{rates[check]} per 1,000 words, over {limit}"})
    if m["sentence_cv"] is not None and m["sentence_cv"] < MIN_CV:
        flags.append({"check": "shape.rhythm", "why": f"sentence length CV {m['sentence_cv']} (SD {m['sentence_sd']} words) over "
                      f"{m['prose_sentences']} sentences (flag under {MIN_CV})"})
    if m["paragraph_cv"] is not None and m["paragraph_cv"] < MIN_PARA_CV:
        flags.append({"check": "shape.rhythm", "why": f"paragraph length CV {m['paragraph_cv']} (flag under {MIN_PARA_CV})"})
    if long_enough and m["em_dash_per_1k"] > MAX_EM_DASH and "em-dash" not in allow:
        flags.append({"check": "shape.punctuation", "why": f"{m['em_dash_per_1k']} dashes per 1,000 words (human web copy averages about 3)"})
    if m["top_opener"] and m["top_opener"]["share"] > MAX_OPENER:
        flags.append({"check": "shape.rhythm", "why": f"{round(100 * m['top_opener']['share'])}% of sentences open with \"{m['top_opener']['word']}\""})
    if m["mean_word_length"] and m["mean_word_length"] > MAX_WORD_LEN:
        flags.append({"check": "voice.plain", "why": f"mean word length {m['mean_word_length']} letters (human web copy is about 4.9)"})
    if any(h["check"] == "tells.residue" for h in hits):
        flags.append({"check": "tells.residue", "why": "residue, a placeholder or a markup leak is on the live page"})
    return flags


def scan(page, allow=frozenset()):
    layout = layout_of(page)
    blocks = [b for b in layout["blocks"] if not b["chrome"]]
    actions = [a for a in layout["actions"] if not a["chrome"]]
    hits = []
    for b in blocks + [{**a, "kind": "action", "tag": "a"} for a in actions]:
        kind = "action" if b["kind"] == "action" else kind_of(b)
        hits += [{**h, "kind": kind, "section": b["section"], "block": b["text"][:200]} for h in lint(b["text"], allow)]
    hits += [{**h, "kind": "structure", "block": None} for h in structure_hits(blocks, allow)]
    # The title and meta description are what search results and shared links show, so they're copy too.
    for field in ("title", "description"):
        hits += [{**h, "kind": field, "section": None, "block": layout[field]} for h in lint(layout.get(field) or "", allow)]
    hrefs = [a["href"] for a in layout["actions"] if a.get("href")]
    hits += [{"check": "tells.residue", "label": "AI tracking parameter in a link", "text": h, "kind": "link", "section": None, "block": None}
             for h in hrefs if re.search(r"utm_source=(chatgpt|openai|perplexity|copilot|gemini|claude)", h, re.I)]
    m = metrics(blocks)
    counts = defaultdict(int)
    for h in hits:
        counts[h["check"]] += 1
    rates = {c: per_1k(n, m["words"]) for c, n in sorted(counts.items())}
    seen = defaultdict(set)
    for b in blocks:
        for g in ngrams(b["text"], 5):
            seen[g].add(b["text"])
    sections = defaultdict(set)
    for h in hits:
        if h["section"] is not None and h["check"] != "tells.vocab-weak":
            sections[h["section"]].add(h["check"] + ":" + h["label"])
    return {
        "tells_updated": TELLS["updated"],
        "allowed": sorted(allow),
        "metrics": m,
        "counts": dict(sorted(counts.items())),
        "rates": rates,
        "flags": page_flags(m, rates, counts, hits, allow),
        "clusters": [{"section": k, "tells": sorted(v)} for k, v in sorted(sections.items()) if len(v) >= 3],
        "repeated_phrases": sorted(g for g, texts in seen.items() if len(texts) >= 2)[:10],
        "hits": hits,
        "truncated": page["widths"][P.widths_of(page)[-1]].get("truncated", False),
    }


def parse_allow(value):
    allow = {a.strip() for a in (value or "").split(",") if a.strip()}
    bad = allow - ALLOWABLE
    if bad:
        sys.exit(f"--allow takes {', '.join(sorted(ALLOWABLE))}; not {', '.join(sorted(bad))}")
    return frozenset(allow)


def cmd_scan(args):
    run = Path(args.run)
    result = scan(P.read_json(run / "page.json"), parse_allow(args.allow))
    P.write_json(run / "scan.json", result)
    print(json.dumps({"words": result["metrics"]["words"], "counts": result["counts"], "flags": [f"{f['check']}: {f['why']}" for f in result["flags"]],
                      "clusters": len(result["clusters"])}, indent=2))


# --- reader brief and review -------------------------------------------------------------------------------------

def cmd_brief(args):
    run = Path(args.run)
    page = P.read_json(run / "page.json")
    reader = run / "reader"
    if reader.exists():
        shutil.rmtree(reader)
    (reader / "shots").mkdir(parents=True)
    shots = [s for s in P.shot_list(page) if s["kind"] == "first screen"]
    for s in shots:
        shutil.copy(run / s["file"], reader / s["file"])
    P.write_json(reader / "manifest.json", {"url": page["url"], "shots": shots})
    (reader / "page.md").write_text(P.page_markdown(page))
    shutil.copy(run / "scan.json", reader / "scan.json")
    shutil.copy(args.rubric, reader / "rubric.md")
    shutil.copy(args.context, reader / "context.md")
    print(reader)


def finding_problem(f, ids, page_text):
    if f.get("check") not in ids:
        return f"no such check {f.get('check')!r}"
    if f.get("severity") not in P.SEVERITIES:
        return "severity must be S1 to S4"
    if f.get("slot") not in [*SLOT_LIMITS, None]:
        return f"slot must be one of {', '.join(SLOT_LIMITS)} or null"
    if not (f.get("observed") and f.get("fix")):
        return "observed and fix are both needed"
    if f.get("slot") and P.normalise(f.get("quote") or "") not in page_text:
        return "a finding with a slot must quote the page's text exactly"
    missing = [k for k in f.get("keep") or [] if P.normalise(k) not in P.normalise(f.get("quote") or "")]
    if missing:
        return f"keep must list words from the quote; not in it: {', '.join(missing)}"
    return None


def review(reply, ids, page):
    page_text = P.normalise(P.page_markdown(page))
    ratings = reply.get("checks", {})
    accepted, rejected = [], []
    for f in reply.get("findings", []):
        problem = finding_problem(f, ids, page_text)
        (rejected if problem else accepted).append({**f, "reason": problem} if problem else f)
    accepted.sort(key=lambda f: P.SEVERITIES.index(f["severity"]))
    for n, f in enumerate(accepted, 1):
        f["id"] = f"F{n}"
    problems = P.rating_problems(ratings, ids)
    return {"problems": problems, "scores": P.lens_scores(ratings, LENSES) if not problems else None,
            "impression": reply.get("impression"), "dismissed": reply.get("dismissed", []), "ratings": ratings,
            "accepted": accepted, "rejected": rejected}


def cmd_review(args):
    run = Path(args.run)
    result = review(P.read_json(args.reply), P.check_ids(args.rubric), P.read_json(run / "page.json"))
    P.write_json(run / "review.json", result)
    print(json.dumps({"problems": result["problems"], "scores": result["scores"],
                      "verdict": (result["impression"] or {}).get("verdict"), "accepted": len(result["accepted"]),
                      "rejected": [f["reason"] for f in result["rejected"]]}, indent=2))
    sys.exit(1 if result["problems"] else 0)


# --- rewrite variants ---------------------------------------------------------------------------------------------

def slot_kind(slot):
    return slot.rsplit(".", 1)[-1]


def numbers_in(text):
    return {n.rstrip(".,") for n in re.findall(r"\d[\d,.]*", re.sub(r"\[[^\]]*\]", "", text))}


def gate(slot, text, sources, allow):
    """Why a candidate can't run: a tell, a lost fact, a new number, a changed quote, too long or too hard."""
    reasons = [f"{h['label']}: \"{h['text']}\"" for h in lint(text, allow, placeholders_ok=True) if h["check"] != "tells.vocab-weak"]
    current = slot.get("current") or ""
    if len(re.findall(r"—| – ", text)) > (1 if "em-dash" not in allow else 99):
        reasons.append("more than one dash")
    kind, n = slot_kind(slot["slot"]), len(P.words_of(text))
    limit = SLOT_LIMITS[kind] or max(round(1.3 * len(P.words_of(current))), len(P.words_of(current)) + 8)
    if n > limit:
        reasons.append(f"{n} words, over {limit} for this {kind}")
    reasons += [f"number not in the page or context: {x}" for x in P.unsourced_numbers(text, sources)]
    reasons += [f"drops the number {x}" for x in sorted(numbers_in(current) - numbers_in(text))]
    reasons += [f"drops a fact it must keep: {k}" for k in slot.get("keep", []) if P.normalise(k) not in P.normalise(text)]
    reasons += [f"rewords a quotation: {q}" for q in re.findall(r"[“\"]([^”\"]{8,})[”\"]", current) if q not in text]
    grade = P.readability([text]) if len(P.sentences_of(text)) >= 3 else None
    if grade and grade["grade"] > MAX_GRADE:
        reasons.append(f"reading grade {grade['grade']}, over {MAX_GRADE}")
    return reasons


def variant_problems(slots):
    problems = []
    for s in slots:
        if slot_kind(s.get("slot", "")) not in SLOT_LIMITS:
            problems.append(f"{s.get('slot')}: slot must end in .{', .'.join(SLOT_LIMITS)}")
        if not 3 <= len(s.get("variants", [])) <= 5:
            problems.append(f"{s.get('slot')}: needs 3 to 5 variants")
        if not s.get("must_fix"):
            problems.append(f"{s.get('slot')}: must_fix needs the problem a rewrite has to solve")
        cuts = sum(not v.get("text") for v in s.get("variants", []))
        if cuts > 1 or (cuts and slot_kind(s.get("slot", "")) not in ("body", "list")):
            problems.append(f"{s.get('slot')}: one cut (empty text) at most, and only in a body or list slot")
    return problems


def lenses_for(slot, sell):
    """The slot kind's lenses. On a page whose job is to sell, every slot is judged on sell; on any other, none is."""
    lenses = [lens for lens in SLOT_LENSES[slot_kind(slot)] if lens != "sell"]
    return lenses + ["sell"] if sell else lenses


def cmd_variants(args):
    run = Path(args.run)
    slots = P.read_json(args.file)
    problems = variant_problems(slots)
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    allow = parse_allow(args.allow)
    reader = run / "reader"
    sources = numbers_in((reader / "page.md").read_text() + (reader / "context.md").read_text())
    judge = run / "judge"
    if judge.exists():
        shutil.rmtree(judge)
    judge.mkdir()
    key, blind, report = {}, [], []
    for i, s in enumerate(slots):
        kept = [{"angle": "current", "text": s["current"], "gates": gate(s, s["current"], sources, allow)}] if s.get("current") else []
        dropped = []
        for v in s["variants"]:
            reasons = gate(s, v["text"], sources, allow)
            (dropped if reasons else kept).append({**v, "gates": reasons})
        random.Random(i).shuffle(kept)
        ids = [chr(65 + n) for n in range(len(kept))]
        key[s["slot"]] = dict(zip(ids, kept))
        blind.append({"slot": s["slot"], "lenses": lenses_for(s["slot"], args.sell), "must_fix": s["must_fix"],
                      "candidates": [{"id": cid, "text": c["text"] or CUT} for cid, c in zip(ids, kept)]})
        report.append({"slot": s["slot"], "new_kept": sum(c["angle"] != "current" for c in kept),
                       "dropped": [{"angle": d["angle"], "gates": d["gates"]} for d in dropped]})
    P.write_json(judge / "slots.json", blind)
    P.write_json(run / "variants-key.json", key)
    for name in ("page.md", "rubric.md", "context.md"):
        shutil.copy(reader / name, judge / name)
    print(json.dumps(report, indent=2))
    short = [r["slot"] for r in report if r["new_kept"] < 2]
    if short:
        print(f"fewer than 2 new variants left in: {', '.join(short)}")
        sys.exit(2)


# --- before and after, whole site ----------------------------------------------------------------------------------

def compare(before, after, scan_before, scan_after):
    lenses = [{"lens": lens, "before": before["scores"][lens], "after": after["scores"][lens],
               "delta": None if None in (before["scores"][lens], after["scores"][lens]) else after["scores"][lens] - before["scores"][lens]}
              for lens in LENSES]
    worse = [cid for cid, r in after["ratings"].items()
             if r["rating"] in P.RATINGS and before["ratings"].get(cid, {}).get("rating") in P.RATINGS
             and P.RATINGS[r["rating"]] < P.RATINGS[before["ratings"][cid]["rating"]]]
    checks = sorted(set(scan_before["counts"]) | set(scan_after["counts"]))
    tells = {c: {"before": scan_before["counts"].get(c, 0), "after": scan_after["counts"].get(c, 0)} for c in checks}
    return {"lenses": lenses, "regressions": worse, "tells": tells,
            "verdict": {"before": (before.get("impression") or {}).get("verdict"), "after": (after.get("impression") or {}).get("verdict")},
            "new_flags": [f["why"] for f in scan_after["flags"] if f["why"] not in {g["why"] for g in scan_before["flags"]}]}


def cmd_compare(args):
    before, after = P.read_json(args.before), P.read_json(args.after)
    unscored = [name for name, r in (("before", before), ("after", after)) if not r["scores"]]
    if unscored:
        print(f"can't compare: the {' and '.join(unscored)} review has no scores; fix its problems first")
        sys.exit(1)
    scans = [P.read_json(Path(p).parent / "scan.json") for p in (args.before, args.after)]
    print(json.dumps(compare(before, after, *scans), indent=2))


def site(state, site_dir):
    """Per-page tell counts, phrases shared by 3+ pages (boilerplate, usually one component) and identical hits on
    2+ pages (fix once)."""
    rows, phrase_pages, hit_pages = [], defaultdict(set), defaultdict(set)
    for p in state["pages"]:
        run = site_dir / "pages" / p["slug"]
        if not (run / "scan.json").exists():
            rows.append({"slug": p["slug"], "scanned": False})
            continue
        s = P.read_json(run / "scan.json")
        rows.append({"slug": p["slug"], "tier": p.get("tier"), "scanned": True, "words": s["metrics"]["words"],
                     "counts": s["counts"], "flags": len(s["flags"]), "clusters": len(s["clusters"])})
        for b in layout_of(P.read_json(run / "page.json"))["blocks"]:
            if not b["chrome"]:
                for g in ngrams(b["text"], 6):
                    phrase_pages[g].add(p["slug"])
        for h in s["hits"]:
            if h["check"] != "tells.vocab-weak" and h.get("block"):
                hit_pages[(h["check"], h["label"], P.normalise(h["block"]))].add(p["slug"])
    shared = sorted(((g, sorted(v)) for g, v in phrase_pages.items() if len(v) >= 3), key=lambda x: -len(x[1]))[:15]
    repeated = [{"check": c, "label": lab, "block": blk, "pages": sorted(v)} for (c, lab, blk), v in hit_pages.items() if len(v) >= 2]
    return {"pages": rows, "shared_phrases": [{"phrase": g, "pages": v} for g, v in shared], "repeated_hits": repeated}


def cmd_site(args):
    site_dir = Path(args.run)
    result = site(P.read_json(site_dir / "state.json"), site_dir)
    P.write_json(site_dir / "site.json", result)
    print(json.dumps({"pages": len(result["pages"]), "unscanned": [r["slug"] for r in result["pages"] if not r["scanned"]],
                      "shared_phrases": len(result["shared_phrases"]), "repeated_hits": len(result["repeated_hits"])}, indent=2))


def cmd_lint(args):
    hits = [h for h in lint(args.text, parse_allow(args.allow), args.placeholders_ok) if h["check"] != "tells.vocab-weak"]
    print(json.dumps(hits, indent=2))
    sys.exit(1 if hits else 0)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan")
    s.add_argument("--run", required=True)
    s.add_argument("--allow")
    b = sub.add_parser("brief")
    for flag in ("--run", "--rubric", "--context"):
        b.add_argument(flag, required=True)
    r = sub.add_parser("review")
    for flag in ("--run", "--reply", "--rubric"):
        r.add_argument(flag, required=True)
    v = sub.add_parser("variants")
    for flag in ("--run", "--file"):
        v.add_argument(flag, required=True)
    v.add_argument("--sell", action="store_true", help="the page's job is to sell, so slots are also judged on the sell lens")
    v.add_argument("--allow")
    t = sub.add_parser("tally")
    for flag in ("--run", "--scores"):
        t.add_argument(flag, required=True)
    c = sub.add_parser("compare")
    for flag in ("--before", "--after"):
        c.add_argument(flag, required=True)
    sub.add_parser("site").add_argument("--run", required=True)
    lt = sub.add_parser("lint")
    lt.add_argument("--text", required=True)
    lt.add_argument("--allow")
    lt.add_argument("--placeholders-ok", action="store_true")
    args = p.parse_args(argv)
    {"scan": cmd_scan, "brief": cmd_brief, "review": cmd_review, "variants": cmd_variants, "tally": P.cmd_tally,
     "compare": cmd_compare, "site": cmd_site, "lint": cmd_lint}[args.cmd](args)


if __name__ == "__main__":
    main()
