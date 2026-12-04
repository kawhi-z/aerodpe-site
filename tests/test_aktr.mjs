import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const AktrParser = require("../aktr-parser.js");

const dataPath = path.resolve("./data/acs-index.json");
const data = JSON.parse(fs.readFileSync(dataPath, "utf-8"));
assert.equal(data.total, 2722, "Expected 2722 indexed FAA ACS elements");

const catalog = new Map(data.items.map((item) => [item.code, item]));
assert.equal(catalog.size, 2722, "Expected 2722 unique ACS codes");

// 1. Test messy OCR text repair matching AktrScan.swift
const messyInput = "Score 82% Missed: PA.1.B.K1, PA,I,E,K1, IR.l.B.K1, CA.I.A.K1, PA.I.B.K1a, PA.I.A.K1z";
const res = AktrParser.resolveDecodedCodes(messyInput, catalog);
const decodedCodes = res.matched.map((m) => m.entry.code);

assert.ok(decodedCodes.includes("PA.I.B.K1"), "Should OCR-repair PA.1.B.K1 -> PA.I.B.K1");
assert.ok(decodedCodes.includes("PA.I.E.K1"), "Should repair comma separators PA,I,E,K1 -> PA.I.E.K1");
assert.ok(decodedCodes.includes("IR.I.B.K1"), "Should OCR-repair IR.l.B.K1 -> IR.I.B.K1");
assert.ok(decodedCodes.includes("CA.I.A.K1"), "Should decode CA.I.A.K1");
assert.ok(decodedCodes.includes("PA.I.B.K1a"), "Should match official sub-element PA.I.B.K1a directly");

const pa1bk1 = res.matched.find((m) => m.found.code === "PA.I.B.K1" && !m.subMatchedFromBase);
assert.ok(pa1bk1.found.corrected, "PA.1.B.K1 should flag corrected=true");
assert.ok(pa1bk1.found.note.includes("1 to an I"), "Correction note should explain 1 -> an I");

const directSubMatch = res.matched.find((m) => m.found.code === "PA.I.B.K1a");
assert.ok(directSubMatch && !directSubMatch.subMatchedFromBase, "Official sub-element PA.I.B.K1a should match directly");

const fallbackSubMatch = res.matched.find((m) => m.found.code === "PA.I.A.K1z");
assert.ok(fallbackSubMatch && fallbackSubMatch.subMatchedFromBase && fallbackSubMatch.entry.code === "PA.I.A.K1", "Unlisted sub-element PA.I.A.K1z should fall back to PA.I.A.K1");

// 2. Verify all 2722 codes round-trip cleanly through AktrParser
let failures = 0;
for (const item of data.items) {
  const check = AktrParser.resolveDecodedCodes(item.code, catalog);
  if (check.matched.length !== 1 || check.matched[0].entry.code !== item.code) {
    failures += 1;
  }
}
assert.equal(failures, 0, "Every single one of 2,722 ACS codes must decode cleanly");

console.log(`PASS: Verified AKTR parser OCR repair + full round-trip of all ${data.total} FAA ACS codes.`);
