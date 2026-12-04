#!/usr/bin/env python3
"""Best-effort extractor of user-visible UI strings.

Walks a source tree and pulls out the text a user sees: button and menu
labels, titles, settings, dialog text, placeholders and error messages.
Covers SwiftUI/AppKit, React (JSX/TSX), Vue/Svelte/HTML templates,
PHP/Blade, and localization files (.strings, .xcstrings, Android
strings.xml, gettext .po, Laravel lang arrays, JSON locale files).

It is a regex pass, not a parser, so it misses strings built at runtime
and picks up some noise. Treat the output as an inventory to check, not
as ground truth.

Usage:
  extract_ui_strings.py ROOT [--include PATH ...] [--out FILE]

--include limits the scan to some paths under ROOT (one feature, say).
Writes JSON: {"root", "strings": [{text, kind, file, line}], "unique",
"variants"}. "variants" groups strings that differ only by case,
trailing ellipsis or punctuation, which is often terminology drift.
"""

import argparse
import json
import os
import re
import sys

SKIP_DIRS = {
    ".git", "node_modules", "vendor", "Pods", "Carthage", "DerivedData",
    "build", "dist", ".build", ".next", ".nuxt", "out", "target",
    "coverage", "__pycache__", ".venv", "venv", "storage", "ai",
    "tests", "test", "Tests", "__tests__", "spec", "fixtures",
}

SWIFT_PATTERNS = [
    ("text", r'\bText\(\s*"((?:[^"\\]|\\.)*)"'),
    ("button", r'\bButton\(\s*"((?:[^"\\]|\\.)*)"'),
    ("button", r'\bButton\(\s*role:\s*\.\w+\s*,?\s*\)?\s*\{?\s*(?:Text|Label)\(\s*"((?:[^"\\]|\\.)*)"'),
    ("label", r'\bLabel\(\s*"((?:[^"\\]|\\.)*)"'),
    ("setting", r'\bToggle\(\s*"((?:[^"\\]|\\.)*)"'),
    ("setting", r'\bPicker\(\s*"((?:[^"\\]|\\.)*)"'),
    ("setting", r'\bStepper\(\s*"((?:[^"\\]|\\.)*)"'),
    ("setting", r'\bSlider\(.*?label:\s*\{\s*Text\(\s*"((?:[^"\\]|\\.)*)"'),
    ("menu", r'\bMenu\(\s*"((?:[^"\\]|\\.)*)"'),
    ("menu", r'\bCommandMenu\(\s*"((?:[^"\\]|\\.)*)"'),
    ("menu", r'NSMenuItem\(\s*title:\s*"((?:[^"\\]|\\.)*)"'),
    ("menu", r'NSMenu\(\s*title:\s*"((?:[^"\\]|\\.)*)"'),
    ("section", r'\bSection\(\s*"((?:[^"\\]|\\.)*)"'),
    ("section", r'\bGroupBox\(\s*"((?:[^"\\]|\\.)*)"'),
    ("tab", r'\bTab\(\s*"((?:[^"\\]|\\.)*)"'),
    ("link", r'\bNavigationLink\(\s*"((?:[^"\\]|\\.)*)"'),
    ("title", r'\.navigationTitle\(\s*"((?:[^"\\]|\\.)*)"'),
    ("title", r'\.windowTitle\s*=\s*"((?:[^"\\]|\\.)*)"'),
    ("title", r'\bWindow(?:Group)?\(\s*"((?:[^"\\]|\\.)*)"'),
    ("title", r'\bSettings\s*\{\s*.*?\.tabItem\s*\{\s*Label\(\s*"((?:[^"\\]|\\.)*)"'),
    ("tooltip", r'\.help\(\s*"((?:[^"\\]|\\.)*)"'),
    ("placeholder", r'\b(?:TextField|SecureField|TextEditor)\(\s*"((?:[^"\\]|\\.)*)"'),
    ("dialog", r'\.alert\(\s*"((?:[^"\\]|\\.)*)"'),
    ("dialog", r'\.confirmationDialog\(\s*"((?:[^"\\]|\\.)*)"'),
    ("dialog", r'\bAlert\(\s*title:\s*Text\(\s*"((?:[^"\\]|\\.)*)"'),
    ("dialog", r'\bmessage:\s*Text\(\s*"((?:[^"\\]|\\.)*)"'),
    ("dialog", r'\.messageText\s*=\s*"((?:[^"\\]|\\.)*)"'),
    ("dialog", r'\.informativeText\s*=\s*"((?:[^"\\]|\\.)*)"'),
    ("button", r'\.addButton\(\s*withTitle:\s*"((?:[^"\\]|\\.)*)"'),
    ("title", r'\.title\s*=\s*"((?:[^"\\]|\\.)*)"'),
    ("localized", r'String\(\s*localized:\s*"((?:[^"\\]|\\.)*)"'),
    ("localized", r'NSLocalizedString\(\s*"((?:[^"\\]|\\.)*)"'),
    ("localized", r'LocalizedStringKey\(\s*"((?:[^"\\]|\\.)*)"'),
    ("error", r'(?:errorDescription|failureReason|recoverySuggestion)[^"\n]*"((?:[^"\\]|\\.)*)"'),
    ("error", r'\bcase\s+\.\w+(?:\([^)]*\))?\s*:\s*return\s+"((?:[^"\\]|\\.)*)"'),
]

# Attributes in JSX/HTML/Blade whose value a user reads or hears.
ATTR_KINDS = {
    "label": "label", "title": "title", "placeholder": "placeholder",
    "aria-label": "label", "alt": "label", "tooltip": "tooltip",
    "header": "title", "heading": "title", "description": "text",
    "confirmText": "button", "cancelText": "button", "okText": "button",
    "buttonText": "button", "submitLabel": "button", "helperText": "text",
    "errorMessage": "error", "emptyText": "text", "value": "button",
}
ATTR_RE = re.compile(
    r'\b(' + "|".join(re.escape(a) for a in ATTR_KINDS) + r')\s*=\s*(?:"([^"{}<>]*)"|\'([^\'{}<>]*)\'|\{\s*["\'`]([^"\'`{}]*)["\'`]\s*\})'
)
# Text between tags: >Save draft<
TAG_TEXT_RE = re.compile(r'>\s*([^<>{}\n][^<>{}]*?)\s*<')
# Translation calls whose argument is often the English text itself.
TRANS_RE = re.compile(r'''(?:\b__|\btrans|\btrans_choice|@lang|\bt|\bi18n\.t|\$t|\bgettext|\b_)\(\s*(["'])((?:(?!\1).|\\\1)+)\1''')
# Thrown/displayed error messages in JS/TS/PHP.
JS_ERROR_RE = re.compile(r'''\b(?:toast(?:\.\w+)?|alert|notify|showError|setError|message\.\w+)\(\s*(["'`])((?:(?!\1).)+)\1''')

STRINGS_FILE_RE = re.compile(r'^\s*"((?:[^"\\]|\\.)*)"\s*=\s*"((?:[^"\\]|\\.)*)"\s*;', re.M)
ANDROID_RE = re.compile(r'<string\s+name="[^"]+"[^>]*>(.*?)</string>', re.S)
PHP_LANG_RE = re.compile(r'''(["'])[\w.\- ]+\1\s*=>\s*(["'])((?:(?!\2).|\\\2)+)\2''')

LOCALE_DIR_HINTS = ("locales", "locale", "i18n", "lang", "translations", "messages", "l10n")


def looks_like_ui_text(s):
    s = s.strip()
    if len(s) < 2 or len(s) > 200:
        return False
    if not re.search(r"[A-Za-z]", s):
        return False
    # Identifiers, paths, URLs, CSS classes, code.
    if re.fullmatch(r"[a-z0-9_.\-/:#]+", s) and " " not in s:
        return False
    if re.search(r"https?://|\.(?:png|jpg|svg|css|js|php)\b|=>|&&|\|\||;\s*$", s):
        return False
    if s.startswith(("$", "@", "#", "--")):
        return False
    return True


def clean(s):
    s = s.replace('\\"', '"').replace("\\n", " ").replace("&amp;", "&").replace("&nbsp;", " ")
    return re.sub(r"\s+", " ", s).strip()


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def add(out, text, kind, path, line):
    text = clean(text)
    if looks_like_ui_text(text):
        out.append({"text": text, "kind": kind, "file": path, "line": line})


def scan_swift(src, path, out):
    for kind, pat in SWIFT_PATTERNS:
        for m in re.finditer(pat, src):
            add(out, m.group(1), kind, path, line_of(src, m.start()))


def scan_markup(src, path, out):
    """JSX/TSX/Vue/Svelte/HTML/Blade: tag text, attributes, translation calls."""
    for m in ATTR_RE.finditer(src):
        val = m.group(2) or m.group(3) or m.group(4) or ""
        add(out, val, ATTR_KINDS[m.group(1)], path, line_of(src, m.start()))
    for m in TAG_TEXT_RE.finditer(src):
        val = m.group(1)
        # Skip things that are clearly code between generics or comparisons.
        if re.search(r"[=;()]|=>|\bconst\b|\breturn\b", val):
            continue
        add(out, val, "text", path, line_of(src, m.start()))
    for m in TRANS_RE.finditer(src):
        val = m.group(2)
        kind = "localized" if " " in val or val[:1].isupper() else "i18n-key"
        if kind == "i18n-key":
            out.append({"text": val, "kind": kind, "file": path, "line": line_of(src, m.start())})
        else:
            add(out, val, kind, path, line_of(src, m.start()))
    for m in JS_ERROR_RE.finditer(src):
        add(out, m.group(2), "error", path, line_of(src, m.start()))
    for m in re.finditer(r'''throw new \w*Error\(\s*(["'`])((?:(?!\1).)+)\1''', src):
        add(out, m.group(2), "error", path, line_of(src, m.start()))


def flatten_json(obj, prefix=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from flatten_json(v, f"{prefix}.{k}" if prefix else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from flatten_json(v, f"{prefix}.{i}")
    elif isinstance(obj, str):
        yield prefix, obj


def scan_xcstrings(src, path, out, keymap):
    try:
        data = json.loads(src)
    except ValueError:
        return
    source_lang = data.get("sourceLanguage", "en")
    for key, entry in (data.get("strings") or {}).items():
        locs = (entry or {}).get("localizations") or {}
        unit = (locs.get(source_lang) or locs.get("en") or {}).get("stringUnit") or {}
        value = unit.get("value") or key
        keymap[key] = value
        add(out, value, "localized", path, 0)


def scan_file(path, rel, out, keymap):
    name = os.path.basename(path)
    ext = os.path.splitext(name)[1].lower()
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            src = f.read()
    except OSError:
        return
    lower_parts = [p.lower() for p in rel.split(os.sep)]
    in_locale_dir = any(h in lower_parts for h in LOCALE_DIR_HINTS) or any(p.endswith(".lproj") for p in lower_parts)
    english = (
        not any(p.endswith(".lproj") for p in lower_parts)
        or any(p in ("en.lproj", "base.lproj", "en-us.lproj", "en-gb.lproj") for p in lower_parts)
    )

    if ext == ".swift":
        scan_swift(src, rel, out)
    elif ext == ".strings" and english:
        for m in STRINGS_FILE_RE.finditer(src):
            keymap[m.group(1)] = clean(m.group(2))
            add(out, m.group(2), "localized", rel, line_of(src, m.start()))
    elif ext == ".xcstrings":
        scan_xcstrings(src, rel, out, keymap)
    elif ext == ".xml" and name == "strings.xml" and "values" in lower_parts:
        for m in ANDROID_RE.finditer(src):
            add(out, m.group(1), "localized", rel, line_of(src, m.start()))
    elif ext == ".po":
        for m in re.finditer(r'msgid\s+"((?:[^"\\]|\\.)+)"\s*\nmsgstr\s+"((?:[^"\\]|\\.)*)"', src):
            add(out, m.group(2) or m.group(1), "localized", rel, line_of(src, m.start()))
    elif ext == ".json" and in_locale_dir and re.search(r"(^|[/\\._-])en([/\\._-]|$)", rel.lower()):
        try:
            data = json.loads(src)
        except ValueError:
            return
        for key, value in flatten_json(data):
            keymap[key] = clean(value)
            add(out, value, "localized", rel, 0)
    elif ext == ".php" and in_locale_dir and (os.sep + "en" + os.sep) in (os.sep + rel):
        for m in PHP_LANG_RE.finditer(src):
            add(out, m.group(3), "localized", rel, line_of(src, m.start()))
    elif name.endswith(".blade.php") or ext in (".jsx", ".tsx", ".vue", ".svelte", ".html", ".twig"):
        scan_markup(src, rel, out)
    elif ext in (".js", ".ts", ".php"):
        # Only translation and error calls; tag text in plain JS/PHP is too noisy.
        for m in TRANS_RE.finditer(src):
            if " " in m.group(2):
                add(out, m.group(2), "localized", rel, line_of(src, m.start()))
        for m in JS_ERROR_RE.finditer(src):
            add(out, m.group(2), "error", rel, line_of(src, m.start()))


def variant_key(s):
    s = re.sub(r"(\.\.\.|…)$", "", s.strip())
    s = re.sub(r"[.:!?]+$", "", s)
    return s.replace("&", "").lower()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root")
    ap.add_argument("--include", nargs="*", default=None, help="paths under ROOT to limit the scan to")
    ap.add_argument("--out", help="write JSON here instead of stdout")
    args = ap.parse_args()

    root = os.path.abspath(args.root)
    starts = [os.path.join(root, p) for p in args.include] if args.include else [root]
    out, keymap = [], {}
    for start in starts:
        if os.path.isfile(start):
            scan_file(start, os.path.relpath(start, root), out, keymap)
            continue
        for dirpath, dirnames, filenames in os.walk(start):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
            for fn in filenames:
                full = os.path.join(dirpath, fn)
                scan_file(full, os.path.relpath(full, root), out, keymap)

    # Resolve i18n keys against locale files found anywhere in the scan.
    resolved = []
    for s in out:
        if s["kind"] == "i18n-key":
            if s["text"] in keymap and looks_like_ui_text(keymap[s["text"]]):
                resolved.append({**s, "text": keymap[s["text"]], "kind": "localized", "key": s["text"]})
            continue
        resolved.append(s)

    unique = sorted({s["text"] for s in resolved}, key=str.lower)
    groups = {}
    for t in unique:
        groups.setdefault(variant_key(t), set()).add(t)
    variants = [sorted(v) for v in groups.values() if len(v) > 1]

    result = {"root": root, "strings": resolved, "unique": unique, "variants": variants, "extra": []}
    text = json.dumps(result, indent=2, ensure_ascii=False)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print(f"{len(resolved)} strings ({len(unique)} unique, {len(variants)} variant groups) -> {args.out}")
    else:
        print(text)


if __name__ == "__main__":
    sys.exit(main())
