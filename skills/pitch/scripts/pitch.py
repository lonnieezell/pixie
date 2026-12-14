#!/usr/bin/env python3
"""Scripted steps for /pitch. Every subcommand reads and writes files in a run folder (RUN).

  checks   --run RUN                               page.json -> checks.json (text and CTA facts)
  brief    --run RUN --lenses FILE --context FILE  -> RUN/critic/, the critic's sealed folder
  site-brief --run SITE --lenses FILE --context FILE  every page's text and first screens -> SITE/critic/
  review   --run RUN --reply FILE --lenses FILE [--site]  the critic's JSON -> review.json (lens scores, findings)
  variants --run RUN --file FILE --context FILE    rewrite variants -> gates, then RUN/judge/ for a blind judge
  tally    --run RUN --scores FILE                 the judge's scores -> winners.json
  compare  --before FILE --after FILE              two review.json files -> lens deltas and regressions
"""

import argparse
import json
import random
import re
import shutil
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

LENSES = ["first", "story", "position", "proof", "copy", "focus", "fit"]
RATINGS = {"pass": 1.0, "partial": 0.5, "fail": 0.0}
SEVERITIES = ["S1", "S2", "S3", "S4"]
GRUNT = ["first.offer", "first.better", "first.how"]
FILLER = [
    "unlock", "unleash", "empower", "empowers", "empowering", "supercharge", "elevate", "seamless", "seamlessly",
    "cutting-edge", "best-in-class", "world-class", "revolutionary", "revolutionize", "game-changing",
    "game-changer", "next-generation", "next-gen", "innovative", "leverage", "synergy", "robust", "holistic",
    "streamline", "effortless", "effortlessly", "state-of-the-art",
]
VAGUE_CTA = {"learn more", "read more", "click here", "submit", "more", "continue", "go", "details", "send"}
SLOT_WORD_LIMITS = {"headline": 12, "subhead": 30, "cta": 5}
MAX_BODY_GRADE = 9


def read_json(path):
    return json.loads(Path(path).read_text())


def write_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2) + "\n")


# --- text measures -------------------------------------------------------------------------------------------

def words_of(text):
    """Words, counting a number joined to a word ("14-day") as one."""
    return re.findall(r"[A-Za-z][A-Za-z'’-]*|\d[\d,.]*(?:-[A-Za-z]+)*%?", text)


def syllables(word):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    count = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and not w.endswith("le") and count > 1:
        count -= 1
    return max(count, 1)


def sentences_of(text):
    """Sentences, where a line break also ends one, so a heading or a bullet doesn't run into the next line."""
    return [s for s in re.split(r"(?<=[.!?])\s+|\s*\n\s*", text.strip()) if words_of(s)]


def readability(texts):
    """Flesch-Kincaid grade and reading ease over body text. Each text block ends at least one sentence."""
    sentences = [s for t in texts for s in sentences_of(t)]
    words = [w for s in sentences for w in words_of(s) if not w[0].isdigit()]
    if not sentences or not words:
        return None
    syl = sum(syllables(w) for w in words)
    per_sentence = len(words) / len(sentences)
    per_word = syl / len(words)
    long = [s for s in sentences if len(words_of(s)) > 25]
    return {
        "grade": round(0.39 * per_sentence + 11.8 * per_word - 15.59, 1),
        "reading_ease": round(206.835 - 1.015 * per_sentence - 84.6 * per_word, 1),
        "difficult_word_pct": round(100 * sum(syllables(w) >= 3 for w in words) / len(words), 1),
        "avg_sentence_words": round(per_sentence, 1),
        "long_sentences": long[:5],
        "long_paragraphs": [t for t in texts if len(sentences_of(t)) > 3][:5],
    }


def filler_hits(text):
    lowered = text.lower()
    return [w for w in FILLER if re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", lowered)]


# --- checks ----------------------------------------------------------------------------------------------------

def widths_of(page):
    return sorted(page["widths"], key=int)


def body_texts(layout):
    return [b["text"] for b in layout["blocks"] if b["kind"] == "text" and not b["chrome"] and len(words_of(b["text"])) >= 4]


def headline_of(layout):
    headings = [b for b in layout["blocks"] if b["kind"] == "heading" and not b["chrome"]]
    h1 = [b for b in headings if b["level"] == 1]
    first = (h1 or [b for b in headings if b["fold"]] or [None])[0]
    return {"text": first["text"], "words": len(words_of(first["text"]))} if first else None


def cta_labels(page):
    """Each action label with how often it appears, outside the nav and footer, and where."""
    widest = widths_of(page)[-1]
    labels = {}
    for a in page["widths"][widest]["layout"]["actions"]:
        entry = labels.setdefault(a["text"].lower(), {"label": a["text"], "count": 0, "in_chrome": 0, "filled": False, "below_fold": False})
        entry["count" if not a["chrome"] else "in_chrome"] += 1
        entry["filled"] = entry["filled"] or a["filled"]
        entry["below_fold"] = entry["below_fold"] or (not a["chrome"] and not a["fold"])
    for w in widths_of(page):
        fold = {a["text"].lower() for a in page["widths"][w]["layout"]["actions"] if a["fold"]}
        for key, entry in labels.items():
            entry.setdefault("first_screen", {})[w] = key in fold
    return list(labels.values())


def cta_summary(page):
    labels = cta_labels(page)
    filled = [e for e in labels if e["filled"] and e["count"]]
    primary = max(filled, key=lambda e: e["count"] + e["in_chrome"], default=None)
    return {
        "labels": labels,
        "filled_labels": len(filled),
        "primary": primary["label"] if primary else None,
        "primary_in_nav": bool(primary and primary["in_chrome"]),
        "primary_repeats_below_fold": bool(primary and primary["below_fold"]),
        "vague": [e["label"] for e in labels if e["label"].lower() in VAGUE_CTA],
    }


def first_screen(layout):
    actions = [a for a in layout["actions"] if a["fold"]]
    return {
        "words": sum(len(words_of(b["text"])) for b in layout["blocks"] if b["fold"]),
        "actions": len(actions),
        "filled_actions": [a["text"] for a in actions if a["filled"]],
        "exit_links": sum(a["external"] for a in actions),
    }


def forms_of(layout):
    forms = {}
    for f in layout["fields"]:
        entry = forms.setdefault(f["form"], {"form": f["form"], "fields": 0, "required": 0, "labels": []})
        entry["fields"] += 1
        entry["required"] += bool(f["required"])
        entry["labels"].append(f["label"])
    return list(forms.values())


def link_status(url):
    req = urllib.request.Request(url, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except (urllib.error.URLError, OSError):
        return None


def dead_links(layout, page_url):
    """Same-origin action targets that answer 404/410 or don't answer. A CTA that goes nowhere is an S1."""
    origin = urllib.parse.urlsplit(page_url)[:2]
    targets = {}
    for a in layout["actions"]:
        href = (a.get("href") or "").split("#")[0]
        if href and urllib.parse.urlsplit(href)[:2] == origin and origin[0] in ("http", "https"):
            targets.setdefault(href, []).append(a["text"])
    dead = []
    for href, labels in targets.items():
        status = link_status(href)
        if status is None or status in (404, 410):
            dead.append({"href": href, "status": status, "labels": sorted(set(labels))})
    return dead


def checks(page):
    widest = widths_of(page)[-1]
    layout = page["widths"][widest]["layout"]
    texts = body_texts(layout)
    all_text = [b["text"] for b in layout["blocks"] if not b["chrome"]]
    return {
        "words": {"total": sum(len(words_of(t)) for t in all_text), "body": sum(len(words_of(t)) for t in texts)},
        "readability": readability(texts),
        "filler": [{"word": w, "text": t} for t in all_text for w in filler_hits(t)],
        "headline": headline_of(layout),
        "ctas": cta_summary(page),
        "first_screen": {w: first_screen(page["widths"][w]["layout"]) for w in widths_of(page)},
        "forms": forms_of(layout),
        "images": {"total": len(layout["images"]), "without_alt": sum(not i["alt"] for i in layout["images"])},
        "numbers": sum(len(re.findall(r"\d", t)) > 0 for t in texts),
        "truncated": page["widths"][widest].get("truncated", False),
        "dead_links": dead_links(layout, page["url"]),
    }


def cmd_checks(args):
    run = Path(args.run)
    write_json(run / "checks.json", checks(read_json(run / "page.json")))
    print(run / "checks.json")


# --- critic brief -----------------------------------------------------------------------------------------------

def action_line(a):
    style = "button" if a["filled"] else "link"
    return f'- [{style}: "{a["text"]}"' + (f' -> {a["href"]}' if a.get("href") else "") + "]"


def page_markdown(page):
    """The page's text in reading order at the widest width, by section, with the first-screen line marked."""
    widest = widths_of(page)[-1]
    layout = page["widths"][widest]["layout"]
    mobile_fold = {b["text"] for b in page["widths"][widths_of(page)[0]]["layout"]["blocks"] if b["fold"]}
    items = [((b["y"], b["x"]), "block", b) for b in layout["blocks"]] + [((a["y"], a["x"]), "action", a) for a in layout["actions"]]
    items += [((i["y"], i["x"]), "image", i) for i in layout["images"]] + [((f["y"], f["x"]), "field", f) for f in layout["fields"]]
    lines = [f"# {layout['title']}", "", f"Description: {layout['description'] or '(none)'}", ""]
    folded = False
    for section in sorted(layout["sections"], key=lambda s: (s["y"] is None, s["y"] or 0)):
        lines += ["", f"## Section {section['k']} ({section['tag']}{', #' + section['id'] if section['id'] else ''})", ""]
        for y, kind, item in sorted((i for i in items if i[2]["section"] == section["k"]), key=lambda i: i[0]):
            if not folded and not item["fold"]:
                lines.append(f"---- end of the first screen at {widest} wide ----")
                folded = True
            lines.append(render_item(kind, item, mobile_fold))
    return "\n".join(lines) + "\n"


def render_item(kind, item, mobile_fold):
    if kind == "action":
        return action_line(item)
    if kind == "image":
        return f'- [image: "{item["alt"] or "no alt text"}", {item["w"]}x{item["h"]}]'
    if kind == "field":
        return f'- [form field: {item["type"]}, "{item["label"]}"{", required" if item["required"] else ""}]'
    mark = " (in the mobile first screen)" if item["text"] in mobile_fold else ""
    prefix = "#" * (item["level"] + 2) + " " if item["kind"] == "heading" else ""
    return f"{prefix}{item['text']}{mark}"


def shot_list(page):
    shots = []
    for w in widths_of(page):
        entry = page["widths"][w]
        shots.append({"file": entry["fold"], "kind": "first screen", "viewport": int(w)})
        shots += [{"file": s["file"], "kind": "full page", "viewport": int(w), "from_y": s["y"]} for s in entry["segments"]]
    return shots


def cmd_brief(args):
    run = Path(args.run)
    page = read_json(run / "page.json")
    critic = run / "critic"
    if critic.exists():
        shutil.rmtree(critic)
    (critic / "shots").mkdir(parents=True)
    shots = shot_list(page)
    for s in shots:
        shutil.copy(run / s["file"], critic / s["file"])
    write_json(critic / "manifest.json", {"url": page["url"], "light": page.get("light", False), "shots": shots})
    (critic / "page.md").write_text(page_markdown(page))
    shutil.copy(run / "checks.json", critic / "checks.json")
    shutil.copy(args.lenses, critic / "lenses.md")
    shutil.copy(args.context, critic / "context.md")
    print(critic)


def cmd_site_brief(args):
    """SITE/critic/: every page's text and first-screen shots, plus the key pages' BrandScripts and positioning.
    Each page's run folder is SITE/pages/SLUG, as state.json lists it."""
    site = Path(args.run)
    state = read_json(site / "state.json")
    critic = site / "critic"
    if critic.exists():
        shutil.rmtree(critic)
    pages, scripts = [], {}
    for p in state["pages"]:
        run, out = site / "pages" / p["slug"], critic / "pages" / p["slug"]
        out.mkdir(parents=True)
        page = read_json(run / "page.json")
        (out / "page.md").write_text(page_markdown(page))
        shots = [s["file"] for s in shot_list(page) if s["kind"] == "first screen"]
        for f in shots:
            shutil.copy(run / f, out / Path(f).name)
        pages.append({**{k: p[k] for k in ("slug", "url", "tier")}, "page": f"pages/{p['slug']}/page.md",
                      "shots": [f"pages/{p['slug']}/{Path(f).name}" for f in shots]})
        if p["tier"] == "key" and (run / "review.json").exists():
            r = read_json(run / "review.json")
            scripts[p["slug"]] = {"brandscript": r["brandscript"], "positioning": r["positioning"]}
    write_json(critic / "manifest.json", {"base": state["base"], "pages": pages})
    write_json(critic / "scripts.json", scripts)
    shutil.copy(args.lenses, critic / "lenses.md")
    shutil.copy(args.context, critic / "context.md")
    print(critic)


# --- review the critic's reply ----------------------------------------------------------------------------------

def check_ids(lenses_file, site=False):
    """Check IDs and whether each may be rated na, from the lens tables in lenses.md: the page lenses' checks, or
    with site, the site checks."""
    rows = re.findall(r"^\| `([a-z]+)\.([a-z-]+)` \|.*\| (yes|no)\b[^|]*\|\s*$", Path(lenses_file).read_text(), re.M)
    return {f"{lens}.{name}": na == "yes" for lens, name, na in rows if (lens == "site") == site}


def lens_scores(ratings, lenses=LENSES):
    scores = {}
    for lens in lenses:
        rated = [RATINGS[r["rating"]] for cid, r in ratings.items() if cid.split(".")[0] == lens and r["rating"] in RATINGS]
        scores[lens] = round(10 * sum(rated) / len(rated)) if rated else None
    return scores


def rating_problems(ratings, ids):
    problems = [f"{cid}: not rated" for cid in ids if cid not in ratings]
    for cid, r in ratings.items():
        if cid not in ids:
            problems.append(f"{cid}: no such check")
        elif r.get("rating") not in [*RATINGS, "na"]:
            problems.append(f"{cid}: rating must be pass, partial, fail or na")
        elif r["rating"] == "na" and not ids[cid]:
            problems.append(f"{cid}: can't be na")
        elif not r.get("evidence"):
            problems.append(f"{cid}: no evidence")
    return problems


def normalise(text):
    return re.sub(r"\s+", " ", re.sub(r"[“”‘’\"']", "", text)).strip().lower()


def finding_problem(f, ids, shots, page_text):
    if f.get("check") not in ids:
        return f"no such check {f.get('check')!r}"
    if f.get("severity") not in SEVERITIES:
        return "severity must be S1 to S4"
    if f.get("screenshot") not in shots:
        return f"no such screenshot {f.get('screenshot')!r}"
    if f.get("kind") not in ("copy", "structure"):
        return "kind must be copy or structure"
    if not (f.get("observed") and f.get("fix")):
        return "observed and fix are both needed"
    if f["kind"] == "copy" and normalise(f.get("quote") or "") not in page_text:
        return "a copy finding must quote the page's text exactly"
    return None


def review(reply, ids, page):
    shots = {s["file"] for s in shot_list(page)}
    page_text = normalise(page_markdown(page))
    ratings = reply.get("checks", {})
    accepted, rejected = [], []
    for f in reply.get("findings", []):
        problem = finding_problem(f, ids, shots, page_text)
        (rejected if problem else accepted).append({**f, "reason": problem} if problem else f)
    accepted.sort(key=lambda f: SEVERITIES.index(f["severity"]))
    for n, f in enumerate(accepted, 1):
        f["id"] = f"F{n}"
    problems = rating_problems(ratings, ids)
    return {
        "problems": problems,
        "scores": lens_scores(ratings) if not problems else None,
        "grunt": all(ratings.get(c, {}).get("rating") == "pass" for c in GRUNT),
        "grunt_answers": reply.get("grunt"),
        "ratings": ratings,
        "brandscript": reply.get("brandscript"),
        "positioning": reply.get("positioning"),
        "awareness": reply.get("awareness"),
        "accepted": accepted,
        "rejected": rejected,
    }


def site_finding_problem(f, ids, slugs):
    if f.get("check") not in ids:
        return f"no such check {f.get('check')!r}"
    if f.get("severity") not in SEVERITIES:
        return "severity must be S1 to S4"
    if not f.get("pages") or not set(f["pages"]) <= slugs:
        return "pages must name one or more page slugs from the site state"
    if not (f.get("observed") and f.get("fix")):
        return "observed and fix are both needed"
    return None


def site_review(reply, ids, slugs):
    ratings = reply.get("checks", {})
    accepted, rejected = [], []
    for f in reply.get("findings", []):
        problem = site_finding_problem(f, ids, slugs)
        (rejected if problem else accepted).append({**f, "reason": problem} if problem else f)
    accepted.sort(key=lambda f: SEVERITIES.index(f["severity"]))
    for n, f in enumerate(accepted, 1):
        f["id"] = f"X{n}"
    problems = rating_problems(ratings, ids)
    return {"problems": problems, "scores": lens_scores(ratings, ["site"]) if not problems else None,
            "ratings": ratings, "brandscript": reply.get("brandscript"), "accepted": accepted, "rejected": rejected}


def cmd_review(args):
    run = Path(args.run)
    if args.site:
        slugs = {p["slug"] for p in read_json(run / "state.json")["pages"]}
        result = site_review(read_json(args.reply), check_ids(args.lenses, site=True), slugs)
        write_json(run / "site-review.json", result)
        print(json.dumps({"problems": result["problems"], "scores": result["scores"], "accepted": len(result["accepted"]),
                          "rejected": [f["reason"] for f in result["rejected"]]}, indent=2))
        sys.exit(1 if result["problems"] else 0)
    result = review(read_json(args.reply), check_ids(args.lenses), read_json(run / "page.json"))
    write_json(run / "review.json", result)
    print(json.dumps({"problems": result["problems"], "scores": result["scores"], "grunt": result["grunt"],
                      "accepted": len(result["accepted"]), "rejected": [f["reason"] for f in result["rejected"]]}, indent=2))
    sys.exit(1 if result["problems"] else 0)


# --- rewrite variants -------------------------------------------------------------------------------------------

def slot_kind(slot):
    return next((k for k in SLOT_WORD_LIMITS if slot.endswith(k)), None)


def unsourced_numbers(text, sources):
    """Numbers in a variant that appear in neither the page nor the context. Placeholders in [brackets] and list
    markers ("1. Connect your bank") are fine."""
    bare = re.sub(r"\[[^\]]*\]", "", text)
    bare = re.sub(r"(?:^|(?<=\s))\d{1,2}[.)]\s+(?=[A-Z])", "", bare, flags=re.M)
    return [n for n in re.findall(r"\d[\d,.]*", bare) if n.rstrip(".,") not in sources]


def gate(slot, text, sources):
    reasons = [f"filler word: {w}" for w in filler_hits(text)]
    limit = SLOT_WORD_LIMITS.get(slot_kind(slot) or "")
    if limit and len(words_of(text)) > limit:
        reasons.append(f"{len(words_of(text))} words, over {limit} for a {slot_kind(slot)}")
    reasons += [f"number not in the page or context: {n}" for n in unsourced_numbers(text, sources)]
    grade = readability([text]) if len(sentences_of(text)) >= 3 else None
    if grade and grade["grade"] > MAX_BODY_GRADE:
        reasons.append(f"reading grade {grade['grade']}, over {MAX_BODY_GRADE}")
    return reasons


def candidates_for(slot, sources):
    """The current copy (always kept, as the control) plus each variant that passes the gates."""
    kept, dropped = [], []
    if slot.get("current"):
        kept.append({"angle": "current", "text": slot["current"], "gates": gate(slot["slot"], slot["current"], sources)})
    for v in slot["variants"]:
        reasons = gate(slot["slot"], v["text"], sources)
        (dropped if reasons else kept).append({**v, "gates": reasons})
    return kept, dropped


def variant_problems(slots):
    problems = []
    for s in slots:
        if not 3 <= len(s.get("variants", [])) <= 5:
            problems.append(f"{s.get('slot')}: needs 3 to 5 variants")
        bad = [lens for lens in s.get("lenses", []) if lens not in LENSES]
        if bad or not s.get("lenses"):
            problems.append(f"{s.get('slot')}: lenses must be some of {', '.join(LENSES)}")
        if not s.get("must_fix"):
            problems.append(f"{s.get('slot')}: must_fix needs the problem a rewrite has to solve")
    return problems


def cmd_variants(args):
    run = Path(args.run)
    slots = read_json(args.file)
    problems = variant_problems(slots)
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    sources = {n.rstrip(".,") for n in re.findall(r"\d[\d,.]*", page_markdown(read_json(run / "page.json")) + Path(args.context).read_text())}
    judge = run / "judge"
    if judge.exists():
        shutil.rmtree(judge)
    judge.mkdir()
    key, blind, report = {}, [], []
    for i, s in enumerate(slots):
        kept, dropped = candidates_for(s, sources)
        random.Random(i).shuffle(kept)
        ids = [chr(65 + n) for n in range(len(kept))]
        key[s["slot"]] = {cid: c for cid, c in zip(ids, kept)}
        blind.append({"slot": s["slot"], "lenses": s["lenses"], "must_fix": s["must_fix"], "candidates": [{"id": cid, "text": c["text"]} for cid, c in zip(ids, kept)]})
        report.append({"slot": s["slot"], "kept": len(kept), "dropped": [{"angle": d["angle"], "gates": d["gates"]} for d in dropped]})
    write_json(judge / "slots.json", blind)
    write_json(run / "variants-key.json", key)
    for name in ("page.md", "lenses.md", "context.md"):
        shutil.copy(run / "critic" / name, judge / name)
    print(json.dumps(report, indent=2))


# --- tally the judge's scores -----------------------------------------------------------------------------------

REPEAT_WORDS = 5


def rank(scores, lenses, texts):
    """Candidates best first: first on the most lenses, then the higher total, then the shorter text."""
    wins = {cid: 0 for cid in scores}
    for lens in lenses:
        best = max(s[lens] for s in scores.values())
        for cid, s in scores.items():
            wins[cid] += s[lens] == best
    totals = {cid: sum(s[l] for l in lenses) for cid, s in scores.items()}
    return sorted(scores, key=lambda cid: (-wins[cid], -totals[cid], len(words_of(texts[cid])), cid)), wins, totals


def phrases(text):
    """Every run of REPEAT_WORDS words, ignoring placeholders, case and punctuation."""
    w = [x.lower() for x in words_of(re.sub(r"\[[^\]]*\]", "", text))]
    return {" ".join(w[i:i + REPEAT_WORDS]) for i in range(len(w) - REPEAT_WORDS + 1)}


def choose(order, fixes, texts, used):
    """The best-ranked candidate that the judge says fixes the finding and that repeats no phrase an earlier slot's
    winner used (`used` maps each phrase to its slot). Falls back to the best fixing one, then the best overall."""
    fixing = [cid for cid in order if fixes[cid]]
    pool = fixing or order
    fresh = [cid for cid in pool if not phrases(texts[cid]) & used.keys()]
    best = (fresh or pool)[0]
    return best, {"fixes_finding": bool(fixing), "repeats_earlier_winner": best not in fresh,
                  "passed_over": order[:order.index(best)]}


def pass_reason(fixes, text, used):
    if not fixes:
        return "doesn't fix the finding"
    phrase = sorted(phrases(text) & used.keys())[0]
    return f'repeats "{phrase}" from the {used[phrase]} winner'


def score_problems(entry, slot, key):
    lenses = slot["lenses"]
    if set(entry.get("scores", {})) != set(key):
        return [f"{slot['slot']}: scores must cover exactly candidates {', '.join(sorted(key))}"]
    if set(entry.get("fixes", {})) != set(key) or not all(isinstance(v, bool) for v in entry["fixes"].values()):
        return [f"{slot['slot']}: fixes needs true or false for each of candidates {', '.join(sorted(key))}"]
    return [f"{slot['slot']} {cid}: needs a whole number 0-10 for each of {', '.join(lenses)}"
            for cid, s in entry["scores"].items()
            if any(not (isinstance(s.get(l), int) and 0 <= s[l] <= 10) for l in lenses)]


def tally(slots, scores, key):
    """Slots are tallied in the order variants.json lists them, so earlier slots get first claim on a phrase."""
    by_slot = {e.get("slot"): e for e in scores}
    problems, winners, used = [], [], {}
    for slot in slots:
        entry, cands = by_slot.get(slot["slot"], {}), key[slot["slot"]]
        found = score_problems(entry, slot, cands)
        problems += found
        if found:
            continue
        texts = {cid: c["text"] for cid, c in cands.items()}
        # The finding is about the current copy, so the current copy never fixes it, whatever the judge says.
        fixes = {cid: v and cands[cid]["angle"] != "current" for cid, v in entry["fixes"].items()}
        order, wins, totals = rank(entry["scores"], slot["lenses"], texts)
        best, why = choose(order, fixes, texts, used)
        winners.append({
            "slot": slot["slot"], "winner": cands[best], "keep_current": cands[best]["angle"] == "current",
            "fixes_finding": why["fixes_finding"], "repeats_earlier_winner": why["repeats_earlier_winner"],
            "passed_over": [{"angle": cands[cid]["angle"], "why": pass_reason(fixes[cid], texts[cid], used)}
                            for cid in why["passed_over"]],
            "candidates": [{**cands[cid], "scores": entry["scores"][cid], "fixes": fixes[cid], "wins": wins[cid],
                            "total": totals[cid], "note": entry.get("notes", {}).get(cid)} for cid in order],
        })
        used |= {p: slot["slot"] for p in phrases(texts[best]) if p not in used}
    return problems, winners


def cmd_tally(args):
    run = Path(args.run)
    problems, winners = tally(read_json(run / "judge" / "slots.json"), read_json(args.scores), read_json(run / "variants-key.json"))
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    write_json(run / "winners.json", winners)
    for w in winners:
        flags = [f"passed over {p['angle']}: {p['why']}" for p in w["passed_over"]]
        flags += ["no candidate fixes the finding"] * (not w["fixes_finding"]) + ["repeats an earlier winner"] * w["repeats_earlier_winner"]
        print(f"{w['slot']}: {'keep current' if w['keep_current'] else w['winner']['angle']}" + (f" ({'; '.join(flags)})" if flags else ""))


# --- before and after -------------------------------------------------------------------------------------------

def compare(before, after):
    lenses = [{"lens": l, "before": before["scores"][l], "after": after["scores"][l],
               "delta": None if None in (before["scores"][l], after["scores"][l]) else after["scores"][l] - before["scores"][l]}
              for l in LENSES]
    worse = [cid for cid, r in after["ratings"].items()
             if r["rating"] in RATINGS and before["ratings"].get(cid, {}).get("rating") in RATINGS
             and RATINGS[r["rating"]] < RATINGS[before["ratings"][cid]["rating"]]]
    return {"lenses": lenses, "grunt": {"before": before["grunt"], "after": after["grunt"]}, "regressions": worse}


def cmd_compare(args):
    before, after = read_json(args.before), read_json(args.after)
    unscored = [name for name, r in (("before", before), ("after", after)) if not r["scores"]]
    if unscored:
        print(f"can't compare: the {' and '.join(unscored)} review has no scores; fix its problems first")
        sys.exit(1)
    print(json.dumps(compare(before, after), indent=2))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("checks").add_argument("--run", required=True)
    b = sub.add_parser("brief")
    for flag in ("--run", "--lenses", "--context"):
        b.add_argument(flag, required=True)
    sb = sub.add_parser("site-brief")
    for flag in ("--run", "--lenses", "--context"):
        sb.add_argument(flag, required=True)
    r = sub.add_parser("review")
    for flag in ("--run", "--reply", "--lenses"):
        r.add_argument(flag, required=True)
    r.add_argument("--site", action="store_true", help="review the site critic's reply; RUN is the site run folder")
    v = sub.add_parser("variants")
    for flag in ("--run", "--file", "--context"):
        v.add_argument(flag, required=True)
    t = sub.add_parser("tally")
    for flag in ("--run", "--scores"):
        t.add_argument(flag, required=True)
    c = sub.add_parser("compare")
    for flag in ("--before", "--after"):
        c.add_argument(flag, required=True)
    args = p.parse_args(argv)
    {"checks": cmd_checks, "brief": cmd_brief, "site-brief": cmd_site_brief, "review": cmd_review, "variants": cmd_variants,
     "tally": cmd_tally, "compare": cmd_compare}[args.cmd](args)


if __name__ == "__main__":
    main()
