import { test } from "node:test";
import assert from "node:assert/strict";
import { validateSignup } from "../src/signup.ts";
import { firstInvoiceDate, isTrialOver } from "../src/billing.ts";

test("accepts a valid signup and defaults the plan", () => {
  const result = validateSignup({ email: "a@example.com", age: 30 });
  assert.deepEqual(result, { ok: true, data: { email: "a@example.com", age: 30, plan: "free" } });
});

test("reports a missing age with its path", () => {
  const result = validateSignup({ email: "a@example.com" });
  assert.deepEqual(result, { ok: false, messages: ["age: Required"] });
});

test("uses the custom email message", () => {
  const result = validateSignup({ email: "nope", age: 30 });
  assert.deepEqual(result, { ok: false, messages: ["email: Enter a valid email address"] });
});

test("first invoice is 30 days after signup", () => {
  assert.equal(firstInvoiceDate(new Date(2026, 0, 1)), "2026-01-31");
});

test("trial ends after 14 days", () => {
  assert.equal(isTrialOver(new Date(2026, 0, 1), new Date(2026, 0, 20)), true);
  assert.equal(isTrialOver(new Date(2026, 0, 1), new Date(2026, 0, 10)), false);
});
