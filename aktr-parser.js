(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.AktrParser = factory();
  }
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const TRACK_LABELS = {
    PA: "PPL",
    IR: "IR",
    CA: "CPL",
  };

  const VALID_RE = /^(PA|IR|CA)\.[IVX]{1,6}\.[A-Z]\.[KRS]\d{1,3}[a-z]?$/;
  const EXTRACT_RE =
    /(?<![A-Za-z0-9])([A-Za-z0-9|]{2})\s*([.,])\s*([IVXivxl1|!]{1,6})\s*([.,])\s*([A-Za-z0-9|])\s*([.,])\s*([KkRrSs5])\s*([0-9OoIl|]{1,3})([a-z])?(?![A-Za-z0-9])/g;

  function normalizeText(input) {
    if (!input) return "";
    // Convert fullwidth ASCII forms and non-ASCII dot lookalikes
    let out = String(input).replace(/[\uFF01-\uFF5E]/g, (ch) =>
      String.fromCharCode(ch.charCodeAt(0) - 0xfee0)
    );
    out = out.replace(/[\u00B7\u2024\u3002\uFF61]/g, ".");
    return out;
  }

  function fixSegment(segment, upper, map, changes) {
    let result = "";
    for (let i = 0; i < segment.length; i += 1) {
      const ch = segment[i];
      if (Object.prototype.hasOwnProperty.call(map, ch)) {
        const to = map[ch];
        const exists = changes.some((c) => c.from === ch && c.to === to);
        if (!exists) changes.push({ from: ch, to: to });
        result += to;
      } else {
        result += upper ? ch.toUpperCase() : ch;
      }
    }
    return result;
  }

  function articleFor(letter) {
    return "AEFHILMNORSX".includes(letter) ? "an" : "a";
  }

  function formatNote(raw, changes) {
    if (!changes.length) return null;
    let what = "";
    if (changes.length === 1) {
      const c = changes[0];
      what = `We changed the ${c.from} to ${articleFor(c.to)} ${c.to}.`;
    } else {
      what =
        "We changed " +
        changes.map((c) => `${c.from} to ${c.to}`).join(", ") +
        ".";
    }
    return `Read as \u201C${raw}\u201D. ${what}`;
  }

  /**
   * 1:1 JS port of AeroOral/Model/AktrScan.swift OCR-tolerant ACS code extractor.
   */
  function extractCodes(text) {
    const normalized = normalizeText(text);
    const out = [];
    const index = new Map();
    const letterMap = { "0": "O", "1": "I", "|": "I" };
    const areaMap = { "1": "I", l: "I", "|": "I", "!": "I" };
    const dotMap = { ",": "." };
    const kindMap = { "5": "S" };
    const digitMap = { O: "0", o: "0", I: "1", l: "1", "|": "1" };

    EXTRACT_RE.lastIndex = 0;
    let match;
    while ((match = EXTRACT_RE.exec(normalized)) !== null) {
      const changes = [];
      const prefix = fixSegment(match[1], true, letterMap, changes);
      const dot1 = fixSegment(match[2], false, dotMap, changes);
      const area = fixSegment(match[3], true, areaMap, changes);
      const dot2 = fixSegment(match[4], false, dotMap, changes);
      const task = fixSegment(match[5], true, letterMap, changes);
      const dot3 = fixSegment(match[6], false, dotMap, changes);
      const kind = fixSegment(match[7], true, kindMap, changes);
      let rawNum = match[8];
      let sub = match[9] || "";
      // FAA sub-elements reach letter 'l' (e.g. PA.I.C.K3l). When a real digit precedes lowercase 'l' and no sub-letter matched, keep 'l' as sub-element instead of turning '3l' into '31'.
      if (!sub && /^[0-9OoI|]{1,2}l$/.test(rawNum)) {
        sub = "l";
        rawNum = rawNum.slice(0, -1);
      }
      const num = fixSegment(rawNum, false, digitMap, changes);

      const code = prefix + dot1 + area + dot2 + task + dot3 + kind + num + sub;
      if (!VALID_RE.test(code)) continue;

      const baseCode = sub ? code.slice(0, -1) : code;
      const raw = match[0].replace(/\s+/g, "");
      const found = {
        code: code,
        baseCode: baseCode,
        sub: sub || null,
        raw: raw,
        changes: changes,
        corrected: changes.length > 0,
        note: formatNote(raw, changes),
        trackPrefix: prefix,
        cert: TRACK_LABELS[prefix] || "PPL",
      };

      if (index.has(code)) {
        const existingIdx = index.get(code);
        if (out[existingIdx].corrected && !found.corrected) {
          out[existingIdx] = found;
        }
      } else {
        index.set(code, out.length);
        out.push(found);
      }
    }
    return out;
  }

  function resolveDecodedCodes(inputText, catalogMap) {
    const found = extractCodes(inputText);
    const matched = [];
    const unmatched = [];
    const certCounts = { PPL: 0, IR: 0, CPL: 0 };

    for (const item of found) {
      const entry = catalogMap.get(item.code) || catalogMap.get(item.baseCode);
      if (entry) {
        certCounts[entry.cert] = (certCounts[entry.cert] || 0) + 1;
        matched.push({
          found: item,
          entry: entry,
          subMatchedFromBase: item.code !== entry.code,
        });
      } else {
        unmatched.push(item);
      }
    }

    let dominantCert = "PPL";
    let bestCount = -1;
    for (const [cert, cnt] of Object.entries(certCounts)) {
      if (cnt > bestCount) {
        bestCount = cnt;
        dominantCert = cert;
      }
    }

    return {
      found: found,
      matched: matched,
      unmatched: unmatched,
      dominantCert: bestCount > 0 ? dominantCert : null,
      certCounts: certCounts,
    };
  }

  return {
    extractCodes: extractCodes,
    resolveDecodedCodes: resolveDecodedCodes,
    VALID_RE: VALID_RE,
  };
});
