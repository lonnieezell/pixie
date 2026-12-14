import assert from "node:assert/strict";
import { existsSync, mkdtempSync } from "node:fs";
import { createRequire } from "node:module";
import { homedir, tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath, pathToFileURL } from "node:url";

import { captureWidth, parseOptions } from "../capture.mjs";

const CACHE = process.env.PIXIE_PLAYWRIGHT_DIR || join(homedir(), ".cache", "pixie", "playwright");
const FIXTURE = pathToFileURL(fileURLToPath(new URL("./fixtures/landing.html", import.meta.url))).href;

// What the critic reads is only what a visitor can see: hidden and transparent text must not reach it, and each
// action must say whether it's in the first screen, the nav, or a filled button.
test("extracts only visible text and actions, with sections and first-screen flags", { skip: !existsSync(join(CACHE, "node_modules", "playwright")) }, async () => {
  process.env.PLAYWRIGHT_BROWSERS_PATH = join(CACHE, "browsers");
  const { chromium } = createRequire(join(CACHE, "noop.js"))("playwright");
  const browser = await chromium.launch();
  try {
    const o = parseOptions(["--url", FIXTURE, "--out", mkdtempSync(join(tmpdir(), "pitch-capture-"))]);
    const { layout, segments } = await captureWidth(browser, o, 1280, true);
    const texts = layout.blocks.map((b) => b.text);
    assert.ok(texts.includes("Unlock seamless bookkeeping"));
    assert.ok(!texts.some((t) => /hidden|transparent/.test(t)));
    const trial = layout.actions.filter((a) => a.text === "Start free trial");
    assert.deepEqual(trial.map((a) => [a.chrome, a.fold, a.filled]), [[true, true, true], [false, true, true]]);
    const checklist = layout.actions.find((a) => a.text === "Get the checklist");
    assert.equal(checklist.fold, false);
    assert.equal(layout.sections.find((s) => s.k === checklist.section).id, "plan");
    assert.deepEqual(layout.fields.map((f) => [f.label, f.required]), [["Email", true], ["company", false]]);
    assert.equal(segments.length, 1);
  } finally {
    await browser.close();
  }
});
