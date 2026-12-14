import json
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pitch as P  # noqa: E402

LENSES = Path(__file__).resolve().parents[2] / "references" / "lenses.md"


def item(text, y, section=0, fold=True, chrome=False, **extra):
    return {"text": text, "y": y, "x": 0, "w": 300, "h": 20, "fold": fold, "section": section, "chrome": chrome, **extra}


def make_page():
    blocks = [
        item("Unlock seamless bookkeeping", 100, kind="heading", level=1, tag="h1"),
        item("Ledgerly sorts every receipt for small design studios, so tax day takes an hour.", 160, kind="text", level=None, tag="p"),
        item("How it works", 900, section=1, fold=False, kind="heading", level=2, tag="h2"),
    ]
    actions = [
        item("Start free trial", 10, section=2, chrome=True, tag="a", href="/signup", external=False, filled=True),
        item("Start free trial", 220, tag="a", href="/signup", external=False, filled=True),
        item("Learn more", 240, tag="a", href="/about", external=False, filled=False),
    ]
    sections = [{"k": 0, "tag": "section", "id": None, "heading": None, "y": 90, "h": 700},
                {"k": 1, "tag": "section", "id": "plan", "heading": "How it works", "y": 880, "h": 300},
                {"k": 2, "tag": "nav", "id": None, "heading": None, "y": 0, "h": 60}]
    layout = {"title": "Ledgerly", "description": None, "viewportHeight": 800, "scrollHeight": 1200,
              "sections": sections, "blocks": blocks, "actions": actions, "images": [], "fields": []}
    width = lambda w: {"width": w, "fold": f"shots/fold-{w}.png", "segments": [], "truncated": False, "layout": layout}  # noqa: E731
    return {"url": "http://localhost/", "light": False, "widths": {"390": width(390), "1280": width(1280)}}


class Checks(unittest.TestCase):
    """The measured facts the critic relies on: filler words, the primary CTA and where it repeats."""

    def test_flags_filler_and_finds_the_primary_cta(self):
        c = P.checks(make_page())
        self.assertEqual({h["word"] for h in c["filler"]}, {"unlock", "seamless"})
        self.assertEqual(c["ctas"]["primary"], "Start free trial")
        self.assertTrue(c["ctas"]["primary_in_nav"])
        self.assertFalse(c["ctas"]["primary_repeats_below_fold"])
        self.assertEqual(c["ctas"]["vague"], ["Learn more"])


class Review(unittest.TestCase):
    """Findings must quote the real page, and lens scores follow the stated formula."""

    def test_rejects_unquoted_findings_and_scores_lenses(self):
        ids = P.check_ids(LENSES)
        ratings = {cid: {"rating": "na" if na else "pass", "evidence": "seen"} for cid, na in ids.items()}
        ratings["first.offer"] = {"rating": "fail", "evidence": "slogan only"}
        ratings["first.better"] = {"rating": "partial", "evidence": "vague"}
        good = {"check": "first.offer", "severity": "S1", "kind": "copy", "slot": "hero.headline", "section": 0,
                "screenshot": "shots/fold-390.png", "quote": "Unlock seamless bookkeeping", "observed": "o", "fix": "f"}
        invented = {**good, "quote": "Bookkeeping made easy"}
        result = P.review({"checks": ratings, "findings": [invented, good]}, ids, make_page())
        self.assertEqual([f["quote"] for f in result["accepted"]], ["Unlock seamless bookkeeping"])
        self.assertIn("quote", result["rejected"][0]["reason"])
        first = [cid for cid in ids if cid.startswith("first.")]
        self.assertEqual(result["scores"]["first"], round(10 * (len(first) - 2 + 0.5) / len(first)))
        self.assertFalse(result["grunt"])
        ratings["first.offer"] = {"rating": "na", "evidence": "?"}
        self.assertIn("first.offer: can't be na", P.review({"checks": ratings}, ids, make_page())["problems"])


class Variants(unittest.TestCase):
    """Rewrites can't invent numbers; the winner is first on the most lenses, fixes its finding, and doesn't repeat
    an earlier slot's winner."""

    def test_gates_invented_numbers_then_picks_by_lens_wins(self):
        self.assertEqual(P.gate("hero.cta", "Start your 14-day free trial", {"14"}), [])
        self.assertEqual(P.gate("section.plan", "How it works\n1. Connect your bank.\n2. Snap receipts.\n3. Send books.", set()), [])
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            P.write_json(run / "page.json", make_page())
            P.write_json(run / "checks.json", P.checks(make_page()))
            (run / "shots").mkdir()
            for w in (390, 1280):
                (run / "shots" / f"fold-{w}.png").write_bytes(b"png")
            context = run / "context.md"
            context.write_text("Verified facts: 400 studios use Ledgerly.\n")
            P.cmd_brief(Namespace(run=tmp, lenses=str(LENSES), context=str(context)))
            headline = {"slot": "hero.headline", "must_fix": "say what it is", "lenses": ["first", "story", "copy"],
                        "current": "Unlock seamless bookkeeping",
                        "variants": [{"angle": "offer", "text": "Bookkeeping software for design studios"},
                                     {"angle": "proof", "text": "Trusted by 400 studios"},
                                     {"angle": "outcome", "text": "Join 9,000 happy studios"}]}
            subhead = {"slot": "hero.subhead", "must_fix": "name the outcome", "lenses": ["first", "copy"], "current": None,
                       "variants": [{"angle": "difference", "text": "Bookkeeping software for design studios, ready by April."},
                                    {"angle": "problem", "text": "No more shoeboxes of receipts."},
                                    {"angle": "outcome", "text": "Every receipt sorted, so tax day takes an hour."}]}
            P.write_json(run / "variants.json", [headline, subhead])
            P.cmd_variants(Namespace(run=tmp, file=str(run / "variants.json"), context=str(context)))
            keys = P.read_json(run / "variants-key.json")
            self.assertEqual(sorted(c["angle"] for c in keys["hero.headline"].values()), ["current", "offer", "proof"])
            ids = {slot: {c["angle"]: cid for cid, c in key.items()} for slot, key in keys.items()}
            h, s = ids["hero.headline"], ids["hero.subhead"]
            reply = [
                # offer wins two lenses with a total of 23; proof wins one with the same total.
                {"slot": "hero.headline", "fixes": {h["offer"]: True, h["proof"]: True, h["current"]: False},
                 "scores": {h["offer"]: {"first": 9, "story": 6, "copy": 8}, h["proof"]: {"first": 6, "story": 10, "copy": 7},
                            h["current"]: {"first": 3, "story": 2, "copy": 2}}},
                # difference ranks first but repeats the headline; problem ranks second but doesn't fix the finding.
                {"slot": "hero.subhead", "fixes": {s["difference"]: True, s["problem"]: False, s["outcome"]: True},
                 "scores": {s["difference"]: {"first": 9, "copy": 9}, s["problem"]: {"first": 8, "copy": 8},
                            s["outcome"]: {"first": 7, "copy": 7}}},
            ]
            P.write_json(run / "judge-reply.json", reply)
            P.cmd_tally(Namespace(run=tmp, scores=str(run / "judge-reply.json")))
            winners = {w["slot"]: w for w in P.read_json(run / "winners.json")}
            self.assertEqual(winners["hero.headline"]["winner"]["angle"], "offer")
            self.assertFalse(winners["hero.headline"]["keep_current"])
            self.assertEqual(winners["hero.subhead"]["winner"]["angle"], "outcome")
            self.assertEqual([p["why"] for p in winners["hero.subhead"]["passed_over"]],
                             ['repeats "bookkeeping software for design studios" from the hero.headline winner',
                              "doesn't fix the finding"])


if __name__ == "__main__":
    unittest.main()
