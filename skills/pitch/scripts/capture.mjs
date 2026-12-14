#!/usr/bin/env node
// Capture one marketing page for /pitch: the first screen at each width, the full page in segments at the widest
// width, and the page's visible text, actions, images and form fields in reading order (page.json).
// Playwright loads from Pixie's own cache, never from the target repo.
//
//   node capture.mjs --url URL --out DIR [--viewports 390,1280] [--light] [--storage-state FILE]
//
// --light takes only the first-screen shots and the text, for site pages that get a consistency check.
//
// Exit codes: 0 captured, 1 bad options or the page failed to load, 3 Playwright or Chromium missing from the
// cache. PIXIE_PLAYWRIGHT_DIR points at another cache, for testing.
import { mkdirSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { homedir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const MAX_WIDTH = 1280;
const SEGMENT = 1600;
const MAX_SEGMENTS = 8;
const LOAD_TIMEOUT_MS = 60000;
const CACHE = process.env.PIXIE_PLAYWRIGHT_DIR || join(homedir(), ".cache", "pixie", "playwright");

const toKey = (flag) => flag.replace(/^--/, "").replace(/-(.)/g, (_, c) => c.toUpperCase());

function checkWidths(widths) {
  const bad = widths.find((w) => !(Number.isInteger(w) && w > 0 && w <= MAX_WIDTH));
  if (bad !== undefined) throw new Error(`viewport ${bad} must be a whole number from 1 to ${MAX_WIDTH}`);
  return widths;
}

export function parseOptions(argv) {
  const o = { viewports: "390,1280", light: false };
  for (let i = 0; i < argv.length; i++) {
    const key = toKey(argv[i]);
    if (key === "light") o.light = true;
    else o[key] = argv[++i];
  }
  if (!o.url) throw new Error("--url is required");
  if (!o.out) throw new Error("--out is required");
  o.widths = checkWidths(o.viewports.split(",").map(Number));
  return o;
}

// The functions below run in the page, through the browser's debugging protocol, so the page's CSP doesn't block
// them. installHelpers puts the shared helpers on window.__pitch; each extractor then reads one kind of thing.
function installHelpers() {
  const SEMANTIC = "header, nav, section, article, aside, footer, [role=banner], [role=navigation], [role=region], [role=contentinfo]";
  const CHROME = "nav, footer, [role=navigation], [role=contentinfo]";
  const clean = (s) => (s || "").replace(/\s+/g, " ").trim();
  const box = (el) => {
    if (!el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return null;
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) return null;
    const y = Math.round(r.top + scrollY);
    return { y, h: Math.round(r.height), x: Math.round(r.left), w: Math.round(r.width), fold: y < innerHeight };
  };
  // Pages without semantic sections: the sections are the children of the first container with more than one.
  let container = document.querySelector("main") || document.body;
  while (container.children.length === 1) container = container.children[0];
  const topLevel = (el) => {
    for (let p = el; p && p !== document.body; p = p.parentElement) if (p.parentElement === container) return p;
    return null;
  };
  const ids = new Map();
  const sections = [];
  const register = (sec) => {
    const b = box(sec);
    const heading = sec.querySelector("h1, h2, h3");
    ids.set(sec, sections.length);
    sections.push({ k: sections.length, tag: sec.tagName.toLowerCase(), id: sec.id || null, heading: heading ? clean(heading.innerText) : null, y: b ? b.y : null, h: b ? b.h : null });
  };
  const sectionOf = (el) => {
    const sec = el.closest(SEMANTIC) || topLevel(el);
    if (!sec) return null;
    if (!ids.has(sec)) register(sec);
    return ids.get(sec);
  };
  const place = (el, b) => ({ ...b, section: sectionOf(el), chrome: Boolean(el.closest(CHROME)) });
  window.__pitch = { clean, box, place, sections, ACTION: "a[href], button, [role=button], input[type=submit], input[type=button]" };
}

// Text: headings and text elements, plus any element with its own text, never inside an action or a block
// already taken, so no text appears twice.
function extractBlocks() {
  const { clean, box, place, ACTION } = window.__pitch;
  const TEXT = /^(H[1-6]|P|LI|BLOCKQUOTE|FIGCAPTION|DT|DD|TD|TH|SUMMARY|CAPTION)$/;
  const SKIP = /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|IFRAME)$/;
  const taken = new WeakSet();
  const inTaken = (el) => {
    for (let p = el.parentElement; p; p = p.parentElement) if (taken.has(p)) return true;
    return false;
  };
  const candidate = (el) => !SKIP.test(el.tagName) && !el.closest("svg") && !el.closest(ACTION) && !inTaken(el)
    && (TEXT.test(el.tagName) || [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()));
  const blocks = [];
  for (const el of document.body.querySelectorAll("*")) {
    if (!candidate(el)) continue;
    const text = clean(el.innerText);
    const b = text && box(el);
    if (!b) continue;
    taken.add(el);
    const level = /^H[1-6]$/.test(el.tagName) ? Number(el.tagName[1]) : null;
    blocks.push({ kind: level ? "heading" : "text", level, tag: el.tagName.toLowerCase(), text, ...place(el, b) });
  }
  return blocks;
}

function extractActions() {
  const { clean, box, place, ACTION } = window.__pitch;
  const actions = [];
  for (const el of document.querySelectorAll(ACTION)) {
    const text = clean(el.innerText || el.value || el.getAttribute("aria-label"));
    const b = text && box(el);
    if (!b) continue;
    const filled = !/^(transparent|rgba\(0, 0, 0, 0\))$/.test(getComputedStyle(el).backgroundColor);
    const href = el.href || null;
    const external = Boolean(href && /^https?:/.test(href) && new URL(href).origin !== location.origin);
    actions.push({ text, tag: el.tagName.toLowerCase(), href, external, filled, ...place(el, b) });
  }
  return actions;
}

function extractMedia() {
  const { clean, box, place } = window.__pitch;
  const images = [...document.querySelectorAll("img, [role=img], video")]
    .map((el) => ({ el, b: box(el) }))
    .filter(({ b }) => b && b.w * b.h >= 2500)
    .map(({ el, b }) => ({ alt: clean(el.getAttribute("alt") || el.getAttribute("aria-label")), tag: el.tagName.toLowerCase(), ...place(el, b) }));
  const labelOf = (el) => clean((el.labels && el.labels[0] && el.labels[0].innerText) || el.getAttribute("aria-label") || el.placeholder || el.name);
  const fields = [...document.querySelectorAll("input, select, textarea")]
    .filter((el) => !["hidden", "submit", "button", "image", "reset"].includes(el.type))
    .map((el) => ({ el, b: box(el) }))
    .filter(({ b }) => b)
    .map(({ el, b }) => ({ type: el.type || el.tagName.toLowerCase(), label: labelOf(el), required: el.required, form: el.form ? [...document.forms].indexOf(el.form) : null, ...place(el, b) }));
  return { images, fields };
}

function extractSummary() {
  const meta = document.querySelector('meta[name="description"]');
  return {
    title: document.title, description: meta ? meta.content : null, viewportHeight: innerHeight,
    scrollHeight: document.documentElement.scrollHeight, sections: window.__pitch.sections,
  };
}

// Sections are registered as the extractors meet them, so the summary is read last.
async function extract(page) {
  await page.evaluate(installHelpers);
  const blocks = await page.evaluate(extractBlocks);
  const actions = await page.evaluate(extractActions);
  const { images, fields } = await page.evaluate(extractMedia);
  return { ...(await page.evaluate(extractSummary)), blocks, actions, images, fields };
}

function loadChromium() {
  process.env.PLAYWRIGHT_BROWSERS_PATH = join(CACHE, "browsers");
  try {
    return createRequire(join(CACHE, "noop.js"))("playwright").chromium;
  } catch {
    return null;
  }
}

// Scroll the whole page once so lazy images load and scroll-triggered sections show, then go back to the top.
async function settle(page) {
  await page.waitForLoadState("networkidle", { timeout: 5000 }).catch(() => {});
  await page.evaluate(async () => {
    for (let y = 0; y < document.documentElement.scrollHeight; y += innerHeight / 2) {
      scrollTo(0, y);
      await new Promise((r) => setTimeout(r, 120));
    }
    scrollTo(0, 0);
  });
  await page.waitForLoadState("networkidle", { timeout: 5000 }).catch(() => {});
  await page.waitForTimeout(300);
}

export async function captureWidth(browser, o, width, full) {
  const viewport = { width, height: width <= 480 ? 844 : 800 };
  const context = await browser.newContext({
    viewport, deviceScaleFactor: 1, reducedMotion: "reduce",
    ...(o.storageState ? { storageState: o.storageState } : {}),
  });
  try {
    const page = await context.newPage();
    const response = await page.goto(o.url, { waitUntil: "load", timeout: LOAD_TIMEOUT_MS });
    if (response && response.status() >= 400) throw new Error(`HTTP ${response.status()} for ${o.url}`);
    await settle(page);
    const fold = `shots/fold-${width}.png`;
    await page.screenshot({ path: join(o.out, fold), animations: "disabled" });
    const layout = await extract(page);
    const segments = [];
    if (full) {
      const height = Math.min(layout.scrollHeight, SEGMENT * MAX_SEGMENTS);
      for (let y = 0, i = 1; y < height; y += SEGMENT, i++) {
        const file = `shots/page-${width}-${i}.png`;
        const clip = { x: 0, y, width, height: Math.min(SEGMENT, height - y) };
        await page.screenshot({ path: join(o.out, file), fullPage: true, clip, animations: "disabled" });
        segments.push({ file, y, height: clip.height });
      }
    }
    return { width, fold, segments, truncated: full && layout.scrollHeight > SEGMENT * MAX_SEGMENTS, layout };
  } finally {
    await context.close();
  }
}

async function main() {
  let o;
  try {
    o = parseOptions(process.argv.slice(2));
  } catch (e) {
    console.error(e.message);
    process.exit(1);
  }
  const chromium = loadChromium();
  if (!chromium) {
    console.error(`Playwright is missing from ${CACHE}. /pixie:design-setup offers to install it.`);
    process.exit(3);
  }
  mkdirSync(join(o.out, "shots"), { recursive: true });
  let browser;
  try {
    browser = await chromium.launch();
  } catch (e) {
    console.error(`Chromium won't start from ${CACHE}/browsers: ${e.message.split("\n")[0]}`);
    process.exit(/Executable doesn't exist/.test(e.message) ? 3 : 1);
  }
  const widest = Math.max(...o.widths);
  const page = { url: o.url, capturedAt: new Date().toISOString(), light: o.light, widths: {} };
  try {
    for (const width of o.widths) page.widths[width] = await captureWidth(browser, o, width, !o.light && width === widest);
  } catch (e) {
    console.error(e.message.split("\n")[0]);
    process.exit(1);
  } finally {
    await browser.close();
  }
  writeFileSync(join(o.out, "page.json"), JSON.stringify(page, null, 2));
  const shots = Object.values(page.widths).reduce((n, w) => n + 1 + w.segments.length, 0);
  console.log(`captured ${shots} screenshots and the text at ${o.widths.join(", ")} wide -> ${o.out}`);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) await main();
