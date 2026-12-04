#!/usr/bin/env python3
"""Lint end-user docs written for non-technical readers.

Blocking checks (errors) and advisory checks (warnings, readability) for
Markdown pages with scribe front matter. Standard library only.

Usage:
  lint_docs.py PATH [PATH ...] [--inventory ui-strings.json]
               [--glossary glossary.md] [--h1-from-front-matter]
               [--desktop] [--summary | --json]

PATH may be a file or a folder (scanned for *.md). The inventory is the
JSON written by extract_ui_strings.py; its "unique" and "extra" lists are
the labels a bolded word may match. Without one, label checks are skipped.

Exit code: 1 when any error is found, else 0.
"""

import argparse
import json
import os
import re
import sys

# Advisory word-count ceilings. Readers arrive mid-task; long pages get skimmed or abandoned.
WORD_LIMITS = {"how-to": 400, "troubleshooting": 700, "concept": 900, "tutorial": 1200, "faq": 800}
# Sections whose lists are plain navigation links and need no lead-in sentence.
NAV_HEADINGS = r"^(related|next steps|what you can do|things you can do|read more|see also)"

PAGE_TYPES = {"tutorial", "how-to", "concept", "reference", "troubleshooting", "faq", "glossary", "release-notes", "index"}

# Required sections per page type: (description, regex matched against H2/H3 text).
REQUIRED = {
    "tutorial": [
        ("What you'll make", r"^what you('|’)ll (make|build|create|do)"),
        ("What you'll need", r"^what you('|’)ll need|^before you start"),
        ("What you just learned", r"^what you (just )?learned|^what you('|’)ve learned"),
        ("Next steps", r"^next steps|^where to go next"),
    ],
    "how-to": [
        ("Before you start", r"^before you (start|begin)"),
        ("Steps", r"^steps$|^steps to |^do it$"),
        ("Result", r"^(the )?result|^what happens next|^check (that )?it worked"),
        ("Related", r"^related"),
    ],
    "concept": [
        ("Why it matters", r"^why .*matter"),
        ("How it works", r"^how .*work|^what happens"),
        ("An example", r"example"),
        ("What you can do with it", r"^what you can do|^things you can do|^put .* to work|^use "),
    ],
    "troubleshooting": [
        ("Quick fix", r"^(the )?quick fix|^try this first"),
        ("Causes and fixes", r"^(other )?causes|^if (that|the quick fix) didn('|’)t work"),
        ("How to prevent it", r"^(how to )?prevent"),
        ("When you ask for help", r"help"),
    ],
    "release-notes": [
        ("Highlights", r"^highlights"),
    ],
}

BANNED = [
    r"delve[sd]?", r"delving", r"seamless(ly)?", r"robust(ly)?", r"leverag(e|es|ed|ing)", r"unlock(s|ed|ing)?",
    r"elevat(e|es|ed|ing)", r"empower(s|ed|ing)?", r"streamlin(e|es|ed|ing)", r"effortless(ly)?",
    r"harness(es|ed|ing)?", r"embark(s|ed|ing)?", r"journey", r"tapestry", r"realm", r"landscape",
    r"game[- ]changer", r"cutting[- ]edge", r"navigat(e|ing) the complexities", r"a testament to",
    r"plays? an? (crucial|pivotal|key|vital) role", r"in today('|’)s fast[- ]paced world", r"when it comes to",
    r"rest assured", r"supercharge", r"revolutioni[sz]e", r"next[- ]level",
]
# Writer-world or UI phrases that contain a banned word but are fine.
BANNED_OK = [r"landscape (orientation|mode|page|format|layout)", r"hero('|’)s journey", r"in landscape\b"]

FILLER = [
    r"additionally", r"furthermore", r"moreover", r"importantly", r"notably", r"ultimately",
    r"in summary", r"in conclusion", r"in essence", r"to sum up", r"overall,",
]
AI_PHRASES = [
    (r"\bit('|’)s worth noting\b|\bit is worth noting\b|\bit('|’)s important to note\b", "signposting"),
    (r"\blet('|’)s (dive|explore|take a look|get started)\b", "signposting"),
    (r"\bin this (guide|article|page|section),? (we|you)('|’)?(ll| will)\b", "signposting"),
    (r"\bnot (just|only|merely) [^.;]{1,60}?[,;—–] ?(it('|’)s|it is|but)\b", "'not just X, it's Y' contrast"),
    (r"\bisn('|’)t (just|only) [^.;]{1,60}?[,;—–] ?(it('|’)s|it is)\b", "'not just X, it's Y' contrast"),
    (r"(^|[.!?]\s+)whether you('|’)re an? \w+", "'Whether you're an X or a Y' opener"),
    (r"\bgreat question\b", "addressing the reader as if they asked"),
    (r"\b(this|our|the|a) (powerful|amazing|incredible|handy|nifty|intuitive|robust|fantastic) (new )?(feature|tool|option|way)\b", "praising the feature"),
    (r"\bhappy (writing|editing|exporting)\b", "cheerleading"),
    (r"\b(we('|’)re sorry|we apologi[sz]e|sorry for (the|any))\b", "apologizing"),
]
HEDGES = r"\b(may|might|could) (potentially|possibly|perhaps)\b|\byou may be able to\b|\bit may be possible\b|\bmight be able to\b"
MINIMIZERS_STEP = r"\b(simply|easy|easily|just|quick|quickly|obviously|please)\b"
MINIMIZERS_ANY = r"\b(simply|obviously|of course)\b"
PLAIN_WORDS = {
    "purchase": "buy", "utilize": "use", "utilise": "use", "utilization": "use", "assist": "help",
    "commence": "start", "facilitate": "help", "prior to": "before", "in order to": "to",
    "subsequently": "then", "approximately": "about", "terminate": "end or stop", "numerous": "many",
    "sufficient": "enough", "modify": "change", "obtain": "get", "require": "need", "initiate": "start",
}
NEG_CONTRACTION = r"\b(don|can|won|isn|aren|doesn|didn|shouldn|wouldn|couldn|mustn|hasn|haven|wasn|weren)('|’)t\b"
DESTRUCTIVE = r"\b(delet\w*|eras\w*|overwrit\w*|permanent\w*|undo|undone|los[et]\w*|discard\w*|replac\w*|wip\w*)\b"
WARN_ADMONITION = r"(warning|caution|danger|important|error|attention)"
DIR_DOC = [
    r"\b(see|shown|listed|described|mentioned|explained|as)\s+(above|below)\b",
    r"\b(the|steps?|section|table|image|screenshot|example|list|picture|button|link|field|menu|option|note|warning|figure|text)\s+(above|below)\b",
    r"\b(above|below)\s+(steps?|sections?|tables?|images?|screenshots?|examples?|lists?)\b",
]
DIR_SCREEN = r"\b(on|to|at|in) the (far )?(left|right|top|bottom)\b|\b(upper|lower|top|bottom)[- ](left|right)\b|\b(left|right)[- ]hand\b"
COLOR_ONLY = r"\b(red|green|blue|yellow|orange|purple|grey|gray)\s+(button|icon|dot|circle|light|badge|arrow|tab|square|indicator)\b"
VAGUE_LINK = {"here", "click here", "this link", "this page", "read more", "more", "link", "this", "learn more", "go here"}
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U0001F000-\U0001F2FF\u2600-\u27BF\u2B50\u2B06\u2194-\u21FF]")
NON_IMPERATIVE = {
    "the", "a", "an", "this", "that", "these", "those", "it", "its", "you", "your", "we", "our", "there",
    "they", "he", "she", "i", "now", "then", "next", "after", "afterwards", "once", "finally", "also",
    "here", "note", "tip", "warning", "first", "second", "third", "lastly", "scribe", "users", "user",
}
ADMONITION_START = re.compile(r"^(?:!!!|\?\?\?)\s*(\w+)|^:::\s*(\w+)|^>\s*\[!(\w+)\]|^>\s*\*\*(\w+)[:.]?\*\*")


# ---------- parsing ----------

def parse_front_matter(text):
    """Return (meta, body, body_start_line). Supports --- YAML-ish --- and <!-- scribe: ... -->."""
    meta, body, offset = {}, text, 0
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S) or re.match(r"^<!--\s*scribe:?\s*\n(.*?)\n-->\s*\n", text, re.S)
    if not m:
        return meta, body, 0
    raw = m.group(1)
    offset = text[: m.end()].count("\n")
    body = text[m.end():]
    key = None
    for line in raw.splitlines():
        item = re.match(r"^\s*-\s+(.*)$", line)
        kv = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if item and key:
            if not isinstance(meta.get(key), list):
                meta[key] = []
            meta[key].append(item.group(1).strip().strip("'\""))
        elif kv:
            key, val = kv.group(1), kv.group(2).strip()
            if val.startswith("[") and val.endswith("]"):
                meta[key] = [v.strip().strip("'\"") for v in val[1:-1].split(",") if v.strip()]
            else:
                meta[key] = val.strip("'\"")
    return meta, body, offset


def blocks_of(body, offset):
    """Split a Markdown body into blocks: heading, para, list, table, quote, admonition. Code is dropped."""
    lines = body.split("\n")
    blocks, i, n = [], 0, len(lines)
    in_code = False
    fence = None

    def push(kind, start, buf, **extra):
        if buf:
            blocks.append({"kind": kind, "line": start + offset + 1, "lines": buf, **extra})

    while i < n:
        line = lines[i]
        stripped = line.strip()
        fm = re.match(r"^\s*(```|~~~)", line)
        if in_code:
            if fm and fm.group(1) == fence:
                in_code = False
            i += 1
            continue
        if fm:
            in_code, fence = True, fm.group(1)
            i += 1
            continue
        if not stripped or re.match(r"^<!--.*-->$", stripped):
            i += 1
            continue
        if stripped.startswith("<!--"):
            while i < n and "-->" not in lines[i]:
                i += 1
            i += 1
            continue
        h = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if h:
            push("heading", i, [line], level=len(h.group(1)), text=h.group(2))
            i += 1
            continue
        adm = ADMONITION_START.match(stripped)
        if adm:
            kind_name = next(g for g in adm.groups() if g).lower()
            start, buf = i, [line]
            i += 1
            if stripped.startswith(">"):
                while i < n and lines[i].strip().startswith(">"):
                    buf.append(lines[i])
                    i += 1
            elif stripped.startswith(":::"):
                while i < n and not lines[i].strip().startswith(":::"):
                    buf.append(lines[i])
                    i += 1
                i += 1
            else:
                while i < n and (lines[i].startswith("    ") or lines[i].startswith("\t") or not lines[i].strip()):
                    if lines[i].strip():
                        buf.append(lines[i])
                    elif i + 1 < n and not (lines[i + 1].startswith("    ") or lines[i + 1].startswith("\t")):
                        break
                    i += 1
            push("admonition", start, buf, name=kind_name)
            continue
        if stripped.startswith("|"):
            start, buf = i, []
            while i < n and lines[i].strip().startswith("|"):
                buf.append(lines[i])
                i += 1
            push("table", start, buf)
            continue
        if stripped.startswith(">"):
            start, buf = i, []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i])
                i += 1
            push("quote", start, buf)
            continue
        lm = re.match(r"^(\s*)(\d+[.)]|[-*+])\s+", line)
        if lm:
            start, items = i, []
            ordered = lm.group(2)[0].isdigit()
            base_indent = len(lm.group(1))
            while i < n:
                cur = lines[i]
                m2 = re.match(r"^(\s*)(\d+[.)]|[-*+])\s+(.*)$", cur)
                if m2 and len(m2.group(1)) <= base_indent + 1:
                    items.append({"line": i + offset + 1, "text": m2.group(3), "nested": []})
                elif m2 and items:
                    items[-1]["nested"].append({"line": i + offset + 1, "text": m2.group(3), "ordered": m2.group(2)[0].isdigit()})
                elif cur.strip() and items and (cur.startswith(" ") or cur.startswith("\t")):
                    if re.match(r"^\s*(```|~~~)", cur):
                        f = re.match(r"^\s*(```|~~~)", cur).group(1)
                        i += 1
                        while i < n and not re.match(r"^\s*" + re.escape(f), lines[i]):
                            i += 1
                    elif not cur.strip().startswith(("!", "<img", "|")):
                        items[-1]["text"] += " " + cur.strip()
                elif not cur.strip():
                    nxt = lines[i + 1] if i + 1 < n else ""
                    if not (re.match(r"^(\s*)(\d+[.)]|[-*+])\s+", nxt) or nxt.startswith("  ") or nxt.startswith("\t")):
                        break
                else:
                    break
                i += 1
            blocks.append({"kind": "list", "line": start + offset + 1, "ordered": ordered, "items": items, "lines": []})
            continue
        start, buf = i, []
        while i < n and lines[i].strip() and not re.match(r"^(#{1,6}\s|\s*(\d+[.)]|[-*+])\s|\s*\||\s*>|\s*```|\s*~~~)", lines[i]):
            buf.append(lines[i])
            i += 1
        if not buf:
            buf.append(lines[i])
            i += 1
        push("para", start, buf)
    return blocks


def plain(md):
    """Markdown inline -> plain text for sentence analysis."""
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", md)
    s = re.sub(r"<img[^>]*>", "", s)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"\[([^\]]*)\]\[[^\]]*\]", r"\1", s)
    s = re.sub(r"`[^`]*`", "code", s)
    s = re.sub(r"<kbd>([^<]*)</kbd>", r"\1", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"(\*\*|__)(.+?)\1", r"\2", s)
    s = re.sub(r"(?<![\w*])[*_](?!\s)(.+?)(?<!\s)[*_](?![\w*])", r"\1", s)
    s = re.sub(r"^\s*>\s?", "", s, flags=re.M)
    return re.sub(r"\s+", " ", s).strip()


ABBREV = re.compile(r"\b(e\.g|i\.e|etc|vs|Dr|Mr|Mrs|Ms|approx|no|fig|ver|v)\.", re.I)


def sentences(text):
    t = ABBREV.sub(lambda m: m.group(0).replace(".", "\u2024"), text)
    t = re.sub(r"(\d)\.(\d)", "\\1\u2024\\2", t)
    parts = re.split(r"(?<=[.!?])[\"”’)]?\s+(?=[\"“(]?[A-Z0-9])", t)
    return [p.replace("\u2024", ".").strip() for p in parts if re.search(r"[A-Za-z]", p)]


def words(sentence):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-]*", sentence)


def syllables(word):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 1
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def norm_label(s):
    s = re.sub(r"\s+", " ", s.replace("&", "").strip())
    s = re.sub(r"(\.\.\.|…|:)$", "", s).strip()
    return s


def label_patterns(texts):
    exact, lower, pats = set(), set(), []
    for t in texts:
        n = norm_label(t)
        if re.search(r"%(\d\$)?[@dsfi]|%lld|\\\(.*?\)|\{[^}]*\}|:\w+\b", n):
            rx = re.escape(n)
            rx = re.sub(r"%\\?\(?\d?\\?\$?(@|d|s|f|i|lld)", ".+", rx)
            rx = re.sub(r"\\\\\\\(.*?\\\)", ".+", rx)
            rx = re.sub(r"\\\{[^}]*\\\}", ".+", rx)
            rx = re.sub(r":\w+", ".+", rx)
            try:
                pats.append(re.compile("^" + rx + "$", re.I))
            except re.error:
                pass
            # "Word Target: \(n)" shows the reader a control named "Word Target".
            m = re.match(r"^([^%\\{:]+?):\s*(%|\\\(|\{|:\w)", n)
            if m:
                exact.add(m.group(1).strip())
                lower.add(m.group(1).strip().lower())
        exact.add(n)
        lower.add(n.lower())
    return exact, lower, pats


# ---------- checks ----------

class Page:
    def __init__(self, path, text):
        self.path = path
        self.meta, self.body, self.offset = parse_front_matter(text)
        self.type = (self.meta.get("type") or "").strip().lower()
        self.blocks = blocks_of(self.body, self.offset)
        self.issues = []

    def add(self, line, sev, rule, msg):
        self.issues.append({"line": line, "severity": sev, "rule": rule, "message": msg})


def is_imperative(step_md):
    s = plain(step_md)
    s = re.sub(r"^optional:\s*", "", s, flags=re.I)
    # Condition first ("If ..., ") and location first ("In the Inspector, ") are allowed.
    for _ in range(2):
        m = re.match(r"^(if|when|once|after|before|to|in|on|from|under|at|inside|within|for|while|with)\b[^,]{0,90},\s*", s, re.I)
        if m:
            s = s[m.end():]
    first = (re.findall(r"[A-Za-z][A-Za-z'’-]*", s) or [""])[0]
    fl = first.lower()
    if not fl or fl in NON_IMPERATIVE:
        return False, first
    if fl.endswith("ing") and fl not in {"bring", "string"}:
        return False, first
    if fl.endswith("ly") and fl not in {"apply", "reply", "supply"}:
        return False, first
    if fl.endswith("ed") and fl not in {"embed", "feed", "seed", "speed", "need", "shred", "proceed", "exceed"}:
        return False, first
    return True, first


def check_text_rules(page, line, text, in_step=False, warning_ctx=False):
    """Word- and phrase-level rules that apply to any prose."""
    low = text.lower()
    ok_spans = [m.span() for rx in BANNED_OK for m in re.finditer(rx, low)]
    for rx in BANNED:
        for m in re.finditer(r"\b" + rx + r"\b", low):
            if any(a <= m.start() < b for a, b in ok_spans):
                continue
            if page.inventory_lower and any(m.group(0) in lab for lab in page.inventory_lower):
                continue
            page.add(line, "error", "banned-word", f"AI-tell word \"{m.group(0)}\". See ai-tells.md for a rewrite.")
    for s in sentences(text):
        sl = s.lower()
        for rx in FILLER:
            if re.match(rx + r"\b", sl):
                page.add(line, "error", "filler-transition", f"Sentence opens with filler \"{s.split()[0]}\": \"{s[:60]}\"")
    for rx, label in AI_PHRASES:
        for m in re.finditer(rx, low):
            page.add(line, "error", "ai-phrase", f"{label}: \"{text[m.start():m.end()][:70]}\"")
    for m in re.finditer(HEDGES, low):
        page.add(line, "error", "hedge", f"Hedging \"{m.group(0)}\". Say what happens, or say plainly that it depends and on what.")
    if in_step:
        for m in re.finditer(MINIMIZERS_STEP, low):
            page.add(line, "error", "minimizer-in-step", f"\"{m.group(0)}\" in a step tells a struggling reader the problem is them. Remove it.")
    else:
        for m in re.finditer(MINIMIZERS_ANY, low):
            page.add(line, "warning", "minimizer", f"\"{m.group(0)}\" talks down to the reader.")
    for word, better in PLAIN_WORDS.items():
        if re.search(r"\b" + word + r"\b", low):
            page.add(line, "warning", "plain-words", f"\"{word}\": prefer \"{better}\".")
    if not page.desktop and re.search(r"\b(click|double-click|right-click|tap)\b", low):
        page.add(line, "warning", "input-neutral", "Use \"select\" (or \"open\", \"choose\") where touch or keyboard is possible.")
    for rx in DIR_DOC:
        for m in re.finditer(rx, low):
            page.add(line, "error", "directional", f"\"{m.group(0)}\" points at a place on the page. Link to the section or name it instead.")
    for m in re.finditer(DIR_SCREEN, low):
        page.add(line, "warning", "screen-position", f"\"{m.group(0)}\": name the area (\"in the **Binder**\") rather than its position, which changes with layout and language.")
    for m in re.finditer(COLOR_ONLY, low):
        page.add(line, "error", "color-only", f"\"{m.group(0)}\" relies on colour. Use the control's label.")
    if warning_ctx:
        for m in re.finditer(NEG_CONTRACTION, without_ui_text(page, text), re.I):
            page.add(line, "error", "contraction-in-warning", f"Write \"{expand(m.group(0))}\" in full in warnings and destructive actions; readers miss the \"n't\".")


def without_ui_text(page, text):
    """Blank out exact quotes of longer UI strings (error messages), which the page must not reword."""
    for s in page.inventory_long:
        if s in text:
            text = text.replace(s, " ")
    return text


def expand(c):
    c = c.lower().replace("’", "'")
    return {"can't": "cannot", "won't": "will not"}.get(c, c.replace("n't", " not"))


def check_labels(page, line, md):
    if page.inventory is None:
        return
    exact, lower, pats = page.inventory
    for m in re.finditer(r"(\*\*|__)(.+?)\1", md):
        inner = m.group(2)
        for part in re.split(r"\s*(?:>|→|›|/)\s*", inner):
            n = norm_label(re.sub(r"<[^>]+>|`", "", part))
            if not n or n.lower() in {"optional", "note", "tip", "warning", "important", "caution"}:
                continue
            if n in exact or any(p.match(n) for p in pats):
                continue
            if n.lower() in lower:
                page.add(line, "warning", "label-case", f"**{n}** matches a UI label only when case is ignored. Copy the exact capitalization.")
                continue
            page.add(line, "error", "unknown-label", f"**{n}** is not in the UI-strings inventory. Use the exact label, or drop the bold if it is emphasis.")


def check_links_images(page, line, md):
    for m in re.finditer(r"!\[([^\]]*)\]\(", md):
        if not m.group(1).strip():
            page.add(line, "error", "image-alt", "Image has no alt text. Describe what the reader should notice in it.")
    for m in re.finditer(r"<img\b[^>]*>", md):
        if not re.search(r"\balt\s*=\s*\"[^\"]+\"", m.group(0)):
            page.add(line, "error", "image-alt", "<img> has no alt text.")
    for m in re.finditer(r"(?<!!)\[([^\]]+)\]\(", md):
        if plain(m.group(1)).lower().strip(" .") in VAGUE_LINK or plain(m.group(1)).lower().startswith("click here"):
            page.add(line, "error", "vague-link", f"Link text \"{m.group(1)}\" doesn't say where it goes. Use the target page's title.")


def heading_case_problems(text, body_caps, inventory_words):
    t = re.sub(r"(\*\*|__)(.+?)\1", "", text)
    t = re.sub(r"`[^`]*`|\[[^\]]*\]\([^)]*\)", "", t)
    ws = re.findall(r"[A-Za-z][A-Za-z'’-]*", t)
    bad = []
    for w in ws[1:]:
        if not w[0].isupper() or w.isupper() or w == "I":
            continue
        if w in body_caps or w in inventory_words:
            continue
        bad.append(w)
    return bad


def check_page(page, glossary_terms):
    meta = page.meta
    if not meta:
        page.add(1, "error", "front-matter", "No front matter. Add title, type, summary, related and app_version.")
    else:
        for k in ("title", "type", "summary"):
            if not meta.get(k):
                page.add(1, "error", "front-matter", f"Front matter is missing \"{k}\".")
        for k in ("related", "app_version"):
            if k not in meta:
                page.add(1, "warning", "front-matter", f"Front matter has no \"{k}\".")
        if page.type and page.type not in PAGE_TYPES:
            page.add(1, "error", "front-matter", f"Unknown type \"{page.type}\". Use one of: {', '.join(sorted(PAGE_TYPES))}.")

    # Proper nouns: words capitalized mid-sentence anywhere in the body prose.
    body_caps = set()
    for b in page.blocks:
        if b["kind"] in ("para", "list", "quote", "admonition", "table"):
            txt = " ".join(b["lines"]) + " " + " ".join(it["text"] for it in b.get("items", []))
            for m in re.finditer(r"(?<=[a-z,;] )([A-Z][A-Za-z'’-]+)", plain(txt)):
                body_caps.add(m.group(1))
    inv_words = set()
    if page.inventory is not None:
        for lab in page.inventory[0]:
            inv_words.update(re.findall(r"[A-Z][A-Za-z'’-]*", lab))

    headings = [b for b in page.blocks if b["kind"] == "heading"]
    h1s = [h for h in headings if h["level"] == 1]
    want_h1 = 0 if page.h1_from_fm else 1
    if len(h1s) != want_h1:
        page.add(h1s[1]["line"] if len(h1s) > 1 else 1, "error", "h1-count",
                 f"Page has {len(h1s)} H1 headings; expected {want_h1}.")
    prev = 1 if not page.h1_from_fm else 1
    for h in headings:
        if h["level"] > prev + 1:
            page.add(h["line"], "error", "heading-skip", f"Heading jumps from H{prev} to H{h['level']}.")
        prev = h["level"]
        txt = h["text"]
        if EMOJI.search(txt):
            page.add(h["line"], "error", "emoji", "Emoji in a heading.")
        if re.search(r"[.!;:]$", txt) or (txt.endswith("?") and page.type != "faq"):
            page.add(h["line"], "error", "heading-punctuation", f"Heading ends with punctuation: \"{txt}\"")
        if re.search(r"\w: \w", plain(txt)):
            page.add(h["line"], "error", "heading-colon", f"Colon-subtitle heading: \"{txt}\". Say it in one plain phrase.")
        bad = heading_case_problems(txt, body_caps, inv_words)
        if bad:
            page.add(h["line"], "error", "heading-case", f"Use sentence case. Capitalized: {', '.join(bad)}")
        if page.type == "faq" and h["level"] == 2 and not txt.endswith("?"):
            page.add(h["line"], "error", "faq-question", "FAQ entries are questions in the reader's words, ending with \"?\".")
        check_text_rules(page, h["line"], plain(txt))

    # How-to title should be a verb phrase.
    title = meta.get("title") or (h1s[0]["text"] if h1s else "")
    if page.type == "how-to" and title:
        ok, first = is_imperative(title)
        if not ok:
            page.add(1, "error", "title-verb", f"How-to title should start with a verb (\"Export your manuscript…\"), not \"{first}\".")

    required = REQUIRED.get(page.type, [])
    htexts = [plain(h["text"]).lower() for h in headings if h["level"] in (2, 3)]
    for label, rx in required:
        if not any(re.search(rx, t) for t in htexts):
            page.add(1, "error", "required-section", f"{page.type} page is missing the \"{label}\" section.")
    if page.type == "release-notes" and not any(re.match(r"^(new|improved|fixed)", t) for t in htexts):
        page.add(1, "error", "required-section", "Release notes need at least one of New, Improved or Fixed.")
    if page.type == "reference" and not any(b["kind"] == "table" for b in page.blocks):
        page.add(1, "error", "required-section", "Reference page has no table. Mirror the UI as setting / what it does / default / notes.")
    if page.type == "glossary" and not [h for h in headings if h["level"] in (2, 3)]:
        page.add(1, "error", "required-section", "Glossary has no term headings.")

    # Walk prose blocks.
    em_dashes = []
    prev_block = None
    para_openers = []
    seen_terms = set()
    page_title_l = (title or "").lower()
    current_heading = None
    for b in page.blocks:
        if b["kind"] == "heading":
            current_heading = b["text"]
        warning_ctx = page.type == "troubleshooting" or (b["kind"] == "admonition" and re.match(WARN_ADMONITION, b.get("name", "")))
        if b["kind"] in ("para", "quote", "admonition"):
            md = " ".join(b["lines"])
            text = plain(re.sub(ADMONITION_START, "", md.strip()))
            ss = sentences(text)
            for s in ss:
                n = len(words(s))
                if n > 25:
                    page.add(b["line"], "error", "sentence-length", f"{n} words (max 25): \"{s[:80]}…\"")
                s_warn = warning_ctx or bool(re.search(DESTRUCTIVE, s, re.I))
                if s_warn and not warning_ctx:
                    for m in re.finditer(NEG_CONTRACTION, without_ui_text(page, s), re.I):
                        page.add(b["line"], "error", "contraction-in-warning", f"Destructive action: write \"{expand(m.group(0))}\" in full.")
            if len(ss) > 5:
                page.add(b["line"], "error", "paragraph-length", f"Paragraph has {len(ss)} sentences (max 5).")
            if b["kind"] == "para" and ss:
                para_openers.append((ss[0].split() or [""])[0].lower())
                if prev_block is not None and prev_block["kind"] == "heading" and ss[0].endswith("?") and page.type != "faq":
                    page.add(b["line"], "warning", "rhetorical-opener", f"Section opens with a question: \"{ss[0][:60]}\". Open with the answer.")
            check_text_rules(page, b["line"], text, warning_ctx=bool(warning_ctx))
            check_labels(page, b["line"], md)
            check_links_images(page, b["line"], md)
            em_dashes += [b["line"]] * len(re.findall(r"—| – ", md))
            check_glossary(page, b["line"], md, glossary_terms, seen_terms, page_title_l)
        elif b["kind"] == "table":
            md = " ".join(b["lines"])
            check_text_rules(page, b["line"], plain(md.replace("|", " . ")))
            check_labels(page, b["line"], md)
            check_links_images(page, b["line"], md)
            em_dashes += [b["line"]] * len(re.findall(r"—", md))
        elif b["kind"] == "list":
            nav = (current_heading is not None and re.match(NAV_HEADINGS, plain(current_heading).lower())
                   and all(re.fullmatch(r"\s*\[[^\]]+\]\([^)]+\)\s*\.?", it["text"]) for it in b["items"]))
            if (prev_block is None or prev_block["kind"] == "heading") and not nav:
                page.add(b["line"], "error", "list-lead-in", "List has no lead-in sentence. Introduce it with a complete sentence.")
            if b["ordered"]:
                if page.type == "concept":
                    page.add(b["line"], "error", "steps-on-concept", "Concept pages don't have numbered steps. Move the procedure to a how-to and link to it.")
                if len(b["items"]) > 7:
                    page.add(b["line"], "error", "procedure-length", f"Procedure has {len(b['items'])} steps (max 7). Split it into sub-tasks.")
            for it in b["items"]:
                md = it["text"]
                text = plain(md)
                is_step = b["ordered"]
                if EMOJI.search(md):
                    page.add(it["line"], "error", "emoji", "Emoji in a list item.")
                ss = sentences(text)
                for s in ss:
                    n = len(words(s))
                    if n > 25:
                        page.add(it["line"], "error", "sentence-length", f"{n} words (max 25): \"{s[:80]}…\"")
                    if not warning_ctx and re.search(DESTRUCTIVE, s, re.I):
                        for m in re.finditer(NEG_CONTRACTION, without_ui_text(page, s), re.I):
                            page.add(it["line"], "error", "contraction-in-warning", f"Destructive action: write \"{expand(m.group(0))}\" in full.")
                if is_step:
                    ok, first = is_imperative(md)
                    if not ok:
                        page.add(it["line"], "error", "step-imperative", f"Step should start with a verb (after any \"If…,\" or \"In the …,\"), not \"{first}\".")
                    if len(ss) > 3 or len(words(text)) > 50:
                        page.add(it["line"], "error", "step-essay", "Step is an essay. Keep one action plus its result; move explanation to a concept page.")
                check_text_rules(page, it["line"], text, in_step=is_step, warning_ctx=bool(warning_ctx))
                check_labels(page, it["line"], md)
                check_links_images(page, it["line"], md)
                em_dashes += [it["line"]] * len(re.findall(r"—| – ", md))
                check_glossary(page, it["line"], md, glossary_terms, seen_terms, page_title_l)
                for nest in it["nested"]:
                    check_text_rules(page, nest["line"], plain(nest["text"]), in_step=nest["ordered"])
                    check_labels(page, nest["line"], nest["text"])
        prev_block = b

    if len(em_dashes) > 1:
        page.add(em_dashes[0], "error", "em-dash",
                 f"{len(em_dashes)} em dashes (lines {', '.join(map(str, em_dashes[:8]))}). Allow at most one; use commas, colons, parentheses or two sentences.")
    if len(para_openers) >= 4:
        top = max(set(para_openers), key=para_openers.count)
        if para_openers.count(top) / len(para_openers) >= 0.6:
            page.add(1, "warning", "sameness", f"{para_openers.count(top)} of {len(para_openers)} paragraphs open with \"{top}\". Vary them.")
    excl = sum(len(re.findall(r"!(?!\[)", " ".join(b["lines"]))) for b in page.blocks if b["kind"] == "para")
    if excl > 1:
        page.add(1, "warning", "exclamation", f"{excl} exclamation marks. Docs aren't marketing; keep at most one.")
    check_links_exist(page)
    readability(page)
    limit = WORD_LIMITS.get(page.type)
    if limit and page.readability and page.readability["words"] > limit:
        page.add(1, "advisory", "length", f"{page.readability['words']} words; a {page.type} page should usually stay under {limit}. Cut what this reader doesn't need right now, or split the page.")


def check_links_exist(page):
    """Relative links to Markdown pages that don't exist. A warning, since later phases may still write them."""
    base = os.path.dirname(page.path)
    for b in page.blocks:
        texts = b["lines"] + [it["text"] for it in b.get("items", [])]
        for t in texts:
            for m in re.finditer(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)", t):
                target = m.group(1).split("#")[0]
                if not target or re.match(r"^[a-z]+:", target) or not target.endswith((".md", ".mdx")):
                    continue
                if not os.path.exists(os.path.normpath(os.path.join(base, target))):
                    page.add(b["line"], "warning", "missing-link-target", f"Link to {target}, which doesn't exist yet.")


def check_glossary(page, line, md, terms, seen, title_l):
    if not terms or page.type == "glossary":
        return
    low = md.lower()
    for term in terms:
        tl = term.lower()
        if tl in seen or tl in title_l:
            continue
        m = re.search(r"\b" + re.escape(tl) + r"s?\b", low)
        if not m:
            continue
        seen.add(tl)
        linked = any(a <= m.start() < b for a, b in (lm.span(1) for lm in re.finditer(r"\[([^\]]+)\]\([^)]+\)", md)))
        if not linked:
            page.add(line, "error", "glossary-first-use", f"First use of \"{term}\" isn't linked. Define it here and link it to the glossary.")


def readability(page):
    sents, wcount, syl = 0, 0, 0
    for b in page.blocks:
        texts = []
        if b["kind"] in ("para", "quote", "admonition"):
            texts = [plain(" ".join(b["lines"]))]
        elif b["kind"] == "list":
            texts = [plain(it["text"]) for it in b["items"]]
        for t in texts:
            for s in sentences(t):
                ws = words(s)
                if not ws:
                    continue
                sents += 1
                wcount += len(ws)
                syl += sum(syllables(w) for w in ws)
    if not sents or wcount < 30:
        page.readability = None
        return
    grade = 0.39 * (wcount / sents) + 11.8 * (syl / wcount) - 15.59
    ease = 206.835 - 1.015 * (wcount / sents) - 84.6 * (syl / wcount)
    target = 10 if page.type == "concept" else 8
    page.readability = {"grade": round(grade, 1), "ease": round(ease, 1), "target_grade": target, "words": wcount}
    if grade > target:
        page.add(1, "advisory", "readability",
                 f"Flesch-Kincaid grade {grade:.1f} (target ≤ {target}), reading ease {ease:.0f}. Shorter sentences and words help; defined terms are fine.")


# ---------- main ----------

def collect(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            for dp, dn, fn in os.walk(p):
                dn[:] = [d for d in dn if not d.startswith(".") and d != "node_modules"]
                out += [os.path.join(dp, f) for f in sorted(fn) if f.endswith((".md", ".mdx"))]
        elif p.endswith((".md", ".mdx")):
            out.append(p)
    return out


def glossary_terms_from(path_or_pages):
    terms = []
    for page in path_or_pages:
        if page.type == "glossary":
            terms += [plain(b["text"]) for b in page.blocks if b["kind"] == "heading" and b["level"] in (2, 3)]
    return [t for t in terms if t and len(t) < 50]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--inventory", help="ui-strings.json from extract_ui_strings.py")
    ap.add_argument("--glossary", help="glossary page, if it isn't among PATHS")
    ap.add_argument("--h1-from-front-matter", action="store_true", help="the site renders title as H1; body has none")
    ap.add_argument("--desktop", action="store_true", help="mouse-and-keyboard app: allow 'click'")
    ap.add_argument("--summary", action="store_true", help="counts by rule and the worst files, not every issue")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    inventory, inv_lower, inv_long = None, set(), []
    if args.inventory:
        with open(args.inventory, encoding="utf-8") as f:
            data = json.load(f)
        texts = list(data.get("unique") or [s["text"] for s in data.get("strings", [])]) + list(data.get("extra") or [])
        inventory = label_patterns(texts)
        inv_lower = {t.lower() for t in texts}
        inv_long = sorted({t for t in texts if len(t) > 15 and "\\(" not in t}, key=len, reverse=True)

    files = collect(args.paths)
    pages = []
    for f in files:
        with open(f, encoding="utf-8") as fh:
            p = Page(f, fh.read())
        p.inventory, p.inventory_lower, p.h1_from_fm = inventory, inv_lower, args.h1_from_front_matter
        p.desktop = args.desktop
        p.inventory_long = inv_long
        pages.append(p)
    gpages = list(pages)
    if args.glossary and not any(os.path.samefile(args.glossary, p.path) for p in pages):
        with open(args.glossary, encoding="utf-8") as fh:
            gpages.append(Page(args.glossary, fh.read()))
    terms = glossary_terms_from(gpages)

    for p in pages:
        check_page(p, terms)
        if inventory is None:
            p.add(1, "warning", "no-inventory", "No UI-strings inventory given; bold labels were not checked.")

    errors = sum(1 for p in pages for i in p.issues if i["severity"] == "error")
    warnings = sum(1 for p in pages for i in p.issues if i["severity"] == "warning")
    if args.json:
        print(json.dumps({"errors": errors, "warnings": warnings, "files": [
            {"path": p.path, "type": p.type, "readability": p.readability,
             "issues": sorted(p.issues, key=lambda i: i["line"])} for p in pages]}, indent=2, ensure_ascii=False))
    elif args.summary:
        by_rule = {}
        for p in pages:
            for i in p.issues:
                key = (i["severity"], i["rule"])
                by_rule[key] = by_rule.get(key, 0) + 1
        print("Issues by rule:")
        for (sev, rule), n in sorted(by_rule.items(), key=lambda kv: (kv[0][0] != "error", -kv[1])):
            print(f"  {n:>5}  {sev:<8} {rule}")
        worst = sorted(pages, key=lambda p: -sum(1 for i in p.issues if i["severity"] == "error"))
        worst = [p for p in worst if any(i["severity"] == "error" for i in p.issues)][:15]
        if worst:
            print("Files with the most errors (run without --summary on these for details):")
            for p in worst:
                print(f"  {sum(1 for i in p.issues if i['severity'] == 'error'):>5}  {p.path}")
        over = [p for p in pages if any(i["rule"] in ("readability", "length") for i in p.issues)]
        print(f"Pages over a readability or length target: {len(over)}")
        print(f"{len(pages)} files, {errors} errors, {warnings} warnings")
    else:
        for p in pages:
            print(p.path + (f"  [{p.type}]" if p.type else ""))
            for i in sorted(p.issues, key=lambda i: (i["line"], i["severity"])):
                print(f"  {i['line']:>4}  {i['severity']:<8} {i['rule']:<22} {i['message']}")
            if p.readability:
                r = p.readability
                print(f"        readability: grade {r['grade']} (target ≤ {r['target_grade']}), ease {r['ease']}, {r['words']} words")
            print()
        print(f"{len(pages)} files, {errors} errors, {warnings} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
