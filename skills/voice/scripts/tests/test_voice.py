import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import voice as V  # noqa: E402


def block(text, y, kind="text", tag="p", level=None, section=0, x=0, w=900):
    return {"text": text, "y": y, "x": x, "w": w, "h": 20, "fold": y < 800, "section": section, "chrome": False,
            "kind": kind, "tag": tag, "level": level}


def page_of(blocks, actions=(), description=None):
    layout = {"title": "t", "description": description, "viewportHeight": 800, "scrollHeight": 3000,
              "sections": [{"k": 0, "tag": "section", "id": None, "heading": None, "y": 0, "h": 3000}],
              "blocks": blocks, "actions": list(actions), "images": [], "fields": []}
    return {"url": "http://localhost/", "widths": {"1280": {"fold": "shots/fold-1280.png", "segments": [], "layout": layout}}}


GENERATED = [
    block("Unlock the power of seamless bookkeeping", 10, "heading", "h1", 1),
    block("It's not just software, it's peace of mind. Ledgerly connects your accounts, ensuring a seamless experience.", 60),
    block("Fast. Simple. Secure.", 110),
    block("Smart receipts", 200, "heading", "h3", 3, x=0, w=300),
    block("Capture every receipt in seconds with our robust tools.", 240, x=0, w=300),
    block("Bank sync", 200, "heading", "h3", 3, x=320, w=300),
    block("Connect every account in seconds with our robust sync.", 240, x=320, w=300),
    block("Tax time", 200, "heading", "h3", 3, x=640, w=300),
    block("Prepare every report in seconds with our robust exports.", 240, x=640, w=300),
    block("I hope this helps! Ready to get started?", 400),
]

PLAIN = [
    block("Bookkeeping for design studios with one to fifteen people", 10, "heading", "h1", 1),
    block("Ledgerly reads your receipts and sorts them into the categories your accountant asks for.", 60),
    block("Most owners we talk to lose a weekend every April. We built this after losing ours.", 110),
    block("It won't run payroll, and it isn't meant for companies with a finance team. QuickBooks is better there.", 160),
]


class Scan(unittest.TestCase):
    """The leads the reader gets: what reads as generated is flagged, and plain specific copy is left alone."""

    def test_flags_a_generated_page(self):
        s = V.scan(page_of(GENERATED, description="Elevate your workflow with the all-in-one bookkeeping platform."))
        labels = {(h["check"], h["label"]) for h in s["hits"]}
        self.assertIn("description", {h["kind"] for h in s["hits"]})
        for expected in [("tells.formula", "marketing formula"), ("tells.constructions", "corrective framing"),
                         ("tells.constructions", "trailing -ing clause"), ("tells.residue", "chatbot residue"),
                         ("shape.lists", "stacked fragments"), ("shape.sections", "matching card grid"),
                         ("tells.vocab", "seamless"), ("tells.vocab", "robust")]:
            with self.subTest(expected=expected):
                self.assertIn(expected, labels)
        self.assertIn("tells.residue", {f["check"] for f in s["flags"]})
        self.assertEqual([c["section"] for c in s["clusters"]], [0])

    def test_leaves_plain_specific_copy_alone(self):
        s = V.scan(page_of(PLAIN))
        self.assertEqual([h for h in s["hits"] if h["check"] != "tells.vocab-weak"], [])
        self.assertEqual(s["flags"], [])


class Gate(unittest.TestCase):
    """A rewrite can't lose a fact, change a quote, add a number or swap one tell for another."""

    def test_drops_variants_that_lose_facts_or_add_tells(self):
        slot = {"slot": "F2.body", "keep": ["no card needed"],
                "current": 'Try it free for 14 days, no card needed. "It saved my April," says Dana Ruiz.'}
        sources = {"14"}
        cases = [
            ('Try it for 14 days, no card needed. "It saved my April," says Dana Ruiz.', []),
            ('Try it for two weeks, no card needed. "It saved my April," says Dana Ruiz.', ["drops the number 14"]),
            ('Try it for 14 days. "It saved my April," says Dana Ruiz.', ["drops a fact it must keep: no card needed"]),
            ('Try it for 14 days, no card needed. "It saved me," says Dana Ruiz.', ["rewords a quotation: It saved my April,"]),
            ('Join 500 studios. Try it for 14 days, no card needed. "It saved my April," says Dana Ruiz.', ["number not in the page or context: 500"]),
            ('Try it for 14 days, no card needed. Real books. Not guesswork. "It saved my April," says Dana Ruiz.', ['masked contrast: "Not guesswork."']),
            ('Try it for 14 days, no card needed. "It saved my April," says Dana Ruiz. [NEEDS: a second customer quote]', []),
            ('', ["drops the number 14", "drops a fact it must keep: no card needed", "rewords a quotation: It saved my April,"]),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(V.gate(slot, text, sources, frozenset()), expected)


if __name__ == "__main__":
    unittest.main()
