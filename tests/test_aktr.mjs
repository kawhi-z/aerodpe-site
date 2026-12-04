import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const AktrParser = require("../aktr-parser.js");

const DOMAIN = "https://aerodpe.krisfun.com";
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

// 3. SEO & Custom Domain Integrity Checks
assert.equal(fs.readFileSync("./CNAME", "utf-8").trim(), "aerodpe.krisfun.com", "CNAME must match aerodpe.krisfun.com");
assert.ok(fs.statSync("./og-card.png").size > 10240, "og-card.png must exist and exceed 10KB");

const robots = fs.readFileSync("./robots.txt", "utf-8");
assert.ok(robots.includes(`${DOMAIN}/sitemap.xml`), "robots.txt must reference custom domain sitemap");

const llms = fs.readFileSync("./llms.txt", "utf-8");
assert.ok(llms.includes(`${DOMAIN}/`) && llms.includes("2,722"), "llms.txt must reference custom domain and 2,722 codes");

const keyFile = fs.readFileSync("./9a7e4c1b8f2d4e6a9c3b5d7f1e8a2c4d.txt", "utf-8").trim();
assert.equal(keyFile, "9a7e4c1b8f2d4e6a9c3b5d7f1e8a2c4d");

const sitemap = fs.readFileSync("./sitemap.xml", "utf-8");
const locs = Array.from(sitemap.matchAll(/<loc>([^<]+)<\/loc>/g), (m) => m[1]);
assert.equal(locs.length, 26, "sitemap.xml must contain exactly 26 canonical URLs");
for (const u of locs) {
  assert.ok(u.startsWith(`${DOMAIN}/`), `Sitemap URL must use custom domain: ${u}`);
  assert.ok(!u.includes("github.io") && !u.includes("aktr-decoder"), `Sitemap URL must not contain stale paths: ${u}`);
  const rel = u.slice(DOMAIN.length + 1);
  const diskPath = path.resolve("./", rel, "index.html");
  assert.ok(fs.existsSync(diskPath), `Missing static HTML file for sitemap URL: ${diskPath}`);
  const htmlText = fs.readFileSync(diskPath, "utf-8");
  assert.ok(htmlText.includes(`<link rel="canonical" href="${u}" />`), `Missing matching canonical tag in ${diskPath}`);
  assert.ok(htmlText.includes("application/ld+json"), `Missing JSON-LD structured data in ${diskPath}`);
}

const legacyRedirect = fs.readFileSync("./aktr-decoder/index.html", "utf-8");
assert.ok(legacyRedirect.includes('name="robots" content="noindex, follow"'), "Legacy redirect must be noindex");
assert.ok(legacyRedirect.includes(`href="${DOMAIN}/"`), "Legacy redirect canonical must point to root domain");

console.log(`PASS: Verified AKTR parser OCR repair + all ${data.total} FAA ACS codes + 26 canonical SEO pages.`);
