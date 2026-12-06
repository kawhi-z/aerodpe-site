(function () {
  "use strict";

  const APP_STORE_URL = "https://apps.apple.com/app/id6842347972";
  const SAMPLE_REPORT =
    "FAA Airman Knowledge Test Report — Private Pilot Airplane (PAR)\n" +
    "Score: 83%\n" +
    "Missed Learning Statement Codes:\n" +
    "PA.I.A.K1, PA.1.B.K1, PA.I.C.K2, PA.I.E.K1, PA.I.F.K1, PA.I.H.K1";

  const dataObj = window.AERODPE_ACS_DATA || { items: [], counts: {} };
  const items = Array.isArray(dataObj.items) ? dataObj.items : [];
  const catalogMap = new Map();
  for (const item of items) {
    catalogMap.set(item.code, item);
  }

  const aktrInput = document.getElementById("aktrInput");
  const decodeBtn = document.getElementById("decodeBtn");
  const sampleBtn = document.getElementById("sampleBtn");
  const clearBtn = document.getElementById("clearBtn");
  const printBtn = document.getElementById("printBtn");
  const decodedSummary = document.getElementById("decodedSummary");
  const decodedResults = document.getElementById("decodedResults");
  const unmatchedBox = document.getElementById("unmatchedBox");

  const searchInput = document.getElementById("searchInput");
  const certPills = document.getElementById("certPills");
  const kindPills = document.getElementById("kindPills");
  const searchStats = document.getElementById("searchStats");
  const searchResults = document.getElementById("searchResults");

  const modalBackdrop = document.getElementById("simModal");
  const modalCloseBtn = document.getElementById("modalCloseBtn");
  const simCodeBadge = document.getElementById("simCodeBadge");
  const simMeta = document.getElementById("simMeta");
  const simQuestion = document.getElementById("simQuestion");
  const simSpeakBtn = document.getElementById("simSpeakBtn");
  const simTimerBtn = document.getElementById("simTimerBtn");
  const simRevealBtn = document.getElementById("simRevealBtn");
  const simCountdownBox = document.getElementById("simCountdownBox");
  const simCountdownNum = document.getElementById("simCountdownNum");
  const simCountdownFill = document.getElementById("simCountdownFill");
  const simDebrief = document.getElementById("simDebrief");
  const simFailText = document.getElementById("simFailText");
  const simPassText = document.getElementById("simPassText");
  const simCitation = document.getElementById("simCitation");

  let activeCert = "ALL";
  let activeKind = "ALL";
  let countdownHandle = null;
  let currentSimEntry = null;
  let decodeTrackTimer = null;

  function track(eventName, props) {
    if (typeof window.DpeTrack === "function") {
      window.DpeTrack(eventName, props);
    }
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderCard(entry, extra) {
    const found = extra && extra.found;
    const isCurated = entry.curated === "1";
    const guideSlug = entry.code.toLowerCase().replace(/\./g, "-");
    const guideBtn = isCurated
      ? `<a class="btn btn-ghost" href="acs/${guideSlug}/">Full FAA Guide →</a>`
      : "";
    const ocrNote = found && found.note ? `<div class="ocr-chip">OCR Fix: ${escapeHtml(found.note)}</div>` : "";
    const subNote =
      extra && extra.subMatchedFromBase
        ? `<div class="ocr-chip">Matched sub-element <strong>${escapeHtml(found.code)}</strong> to parent element <strong>${escapeHtml(entry.code)}</strong></div>`
        : "";

    return `
      <article class="code-card ${isCurated ? "curated" : ""}">
        <div class="code-head">
          <div class="code-badges">
            <span class="badge-code mono">${escapeHtml(entry.code)}</span>
            <span class="badge-cert">${escapeHtml(entry.cert)} · Area ${escapeHtml(entry.areaId)} · Task ${escapeHtml(entry.taskId)}</span>
            <span class="badge-cert">${escapeHtml(entry.kind === "K" ? "Knowledge" : entry.kind === "R" ? "Risk Mgmt" : "Skill")}</span>
            ${isCurated ? '<span class="badge-trap">HIGH-FAIL DPE TRAP</span>' : ""}
          </div>
          <div class="btn-row">
            ${guideBtn}
            <button type="button" class="btn btn-primary sim-trigger" data-code="${escapeHtml(entry.code)}">
              Practice Out Loud (AI DPE)
            </button>
          </div>
        </div>
        <div class="meta-line">${escapeHtml(entry.areaName)} → <strong>${escapeHtml(entry.taskName)}</strong></div>
        <p class="elem-text">${escapeHtml(entry.text)}</p>
        <div class="dpe-preview-box">
          <strong>Likely DPE Question:</strong> ${escapeHtml(entry.dpeQuestion)}
        </div>
        ${ocrNote}${subNote}
      </article>
    `;
  }

  function runDecode(trigger) {
    const raw = aktrInput.value.trim();
    if (!raw) {
      if (decodeTrackTimer) {
        clearTimeout(decodeTrackTimer);
        decodeTrackTimer = null;
      }
      decodedSummary.classList.add("hidden");
      decodedResults.innerHTML = "";
      unmatchedBox.classList.add("hidden");
      return;
    }

    const res = window.AktrParser.resolveDecodedCodes(raw, catalogMap);
    const totalMatched = res.matched.length;
    const ocrFixCount = res.matched.filter((m) => m.found.corrected).length;

    const decodePayload = {
      matched_count: totalMatched,
      unmatched_count: res.unmatched.length,
      ocr_fix_count: ocrFixCount,
      dominant_cert: res.dominantCert || "unknown",
      trigger: trigger || "input",
    };
    if (trigger === "input") {
      if (decodeTrackTimer) clearTimeout(decodeTrackTimer);
      decodeTrackTimer = setTimeout(() => track("web_aktr_decoded", decodePayload), 800);
    } else {
      if (decodeTrackTimer) {
        clearTimeout(decodeTrackTimer);
        decodeTrackTimer = null;
      }
      track("web_aktr_decoded", decodePayload);
    }

    decodedSummary.classList.remove("hidden");
    decodedSummary.innerHTML = `
      <div>
        <strong>${totalMatched} official FAA ACS code${totalMatched === 1 ? "" : "s"} decoded</strong>
        ${res.dominantCert ? ` · Track: <span class="mono">${escapeHtml(res.dominantCert)}</span>` : ""}
        ${ocrFixCount > 0 ? ` · <span style="color:#fbbf24">${ocrFixCount} OCR typo${ocrFixCount === 1 ? "" : "s"} auto-repaired</span>` : ""}
      </div>
      <div class="btn-row no-print">
        ${totalMatched > 0 ? `<button type="button" class="btn btn-secondary" id="inlinePrintBtn">Print Study Sheet</button>` : ""}
        <a class="btn btn-amber" href="${APP_STORE_URL}" target="_blank" rel="noopener">Drill All Missed Codes in DPE True →</a>
      </div>
    `;

    const inlinePrintBtn = document.getElementById("inlinePrintBtn");
    if (inlinePrintBtn) {
      inlinePrintBtn.addEventListener("click", () => {
        track("web_study_sheet_printed", { source: "decoded_summary", matched_count: totalMatched });
        window.print();
      });
    }

    if (totalMatched === 0) {
      decodedResults.innerHTML = `
        <div class="code-card">
          <p class="elem-text" style="margin-bottom:6px;">No matching FAA ACS codes detected yet.</p>
          <p class="meta-line" style="margin-bottom:0;">
            Try pasting codes like <span class="mono">PA.I.B.K1, IR.I.B.K1, CA.I.A.K1</span> — or click "Load Sample PPL AKTR" above.
          </p>
        </div>`;
    } else {
      decodedResults.innerHTML = res.matched
        .map((m) => renderCard(m.entry, { found: m.found, subMatchedFromBase: m.subMatchedFromBase }))
        .join("");
    }

    if (res.unmatched.length > 0) {
      unmatchedBox.classList.remove("hidden");
      unmatchedBox.innerHTML = `
        <strong>Note:</strong> ${res.unmatched.length} formatted code(s) (${res.unmatched
        .map((u) => `<span class="mono">${escapeHtml(u.code)}</span>`)
        .join(", ")}) were not found in the current ACS 6C/8C/7B JSON (older PTS or retired elements).
      `;
    } else {
      unmatchedBox.classList.add("hidden");
    }
  }

  function runSearch() {
    const q = searchInput.value.trim().toLowerCase();
    const filtered = [];
    for (const item of items) {
      if (activeCert !== "ALL" && item.cert !== activeCert) continue;
      if (activeKind !== "ALL" && item.kind !== activeKind) continue;
      if (q) {
        const hay = `${item.code} ${item.areaName} ${item.taskName} ${item.text} ${item.citation}`.toLowerCase();
        if (!hay.includes(q)) continue;
      }
      filtered.push(item);
    }

    // Show curated high-fail traps first when browsing without a query
    const sorted = q
      ? filtered
      : filtered.slice().sort((a, b) => Number(b.curated) - Number(a.curated));

    const shown = sorted.slice(0, 24);
    searchStats.textContent = `Showing ${shown.length} of ${filtered.length} matching elements (Total indexed: ${items.length} across PPL, IR, CPL)`;
    searchResults.innerHTML = shown.map((entry) => renderCard(entry)).join("");
  }

  function stopCountdown() {
    if (countdownHandle) {
      clearInterval(countdownHandle);
      countdownHandle = null;
    }
  }

  function speakText(text) {
    if (!("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.rate = 1.02;
    utter.pitch = 0.96;
    window.speechSynthesis.speak(utter);
  }

  function openSimulator(code) {
    const entry = catalogMap.get(code);
    if (!entry) return;
    currentSimEntry = entry;
    stopCountdown();
    simCountdownBox.classList.add("hidden");
    simDebrief.classList.add("hidden");

    simCodeBadge.textContent = `${entry.code} · ${entry.cert}`;
    simMeta.textContent = `${entry.areaName} — ${entry.taskName}`;
    simQuestion.textContent = entry.dpeQuestion;
    simFailText.textContent = entry.failTrap;
    simPassText.textContent = entry.passAnswer;
    simCitation.textContent = entry.citation;

    modalBackdrop.classList.add("open");
    track("web_dpe_drill_opened", {
      acs_code: entry.code,
      cert: entry.cert,
      curated: entry.curated === "1",
    });
    speakText(entry.dpeQuestion);
  }

  function startCountdown() {
    stopCountdown();
    let remaining = 5.0;
    simCountdownBox.classList.remove("hidden");
    simDebrief.classList.add("hidden");
    simCountdownNum.textContent = "5s";
    simCountdownFill.style.width = "100%";

    countdownHandle = setInterval(() => {
      remaining = Math.max(0, remaining - 0.1);
      simCountdownNum.textContent = `${Math.ceil(remaining)}s`;
      simCountdownFill.style.width = `${(remaining / 5.0) * 100}%`;
      if (remaining <= 0) {
        stopCountdown();
        simCountdownBox.classList.add("hidden");
        simDebrief.classList.remove("hidden");
        if (currentSimEntry) {
          track("web_dpe_drill_revealed", {
            acs_code: currentSimEntry.code,
            cert: currentSimEntry.cert,
            via: "timer",
          });
        }
      }
    }, 100);
  }

  function closeSimulator() {
    stopCountdown();
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
    modalBackdrop.classList.remove("open");
  }

  decodeBtn.addEventListener("click", () => runDecode("button"));
  aktrInput.addEventListener("input", () => runDecode("input"));
  sampleBtn.addEventListener("click", () => {
    aktrInput.value = SAMPLE_REPORT;
    runDecode("sample");
  });
  clearBtn.addEventListener("click", () => {
    aktrInput.value = "";
    runDecode("clear");
  });
  printBtn.addEventListener("click", () => {
    track("web_study_sheet_printed", { source: "header" });
    window.print();
  });

  searchInput.addEventListener("input", runSearch);
  certPills.addEventListener("click", (ev) => {
    const btn = ev.target.closest("button[data-cert]");
    if (!btn) return;
    activeCert = btn.dataset.cert;
    for (const p of certPills.querySelectorAll(".pill")) {
      p.classList.toggle("active", p === btn);
    }
    runSearch();
  });
  kindPills.addEventListener("click", (ev) => {
    const btn = ev.target.closest("button[data-kind]");
    if (!btn) return;
    activeKind = btn.dataset.kind;
    for (const p of kindPills.querySelectorAll(".pill")) {
      p.classList.toggle("active", p === btn);
    }
    runSearch();
  });

  document.body.addEventListener("click", (ev) => {
    const trigger = ev.target.closest(".sim-trigger");
    if (trigger && trigger.dataset.code) {
      openSimulator(trigger.dataset.code);
    }
  });

  modalCloseBtn.addEventListener("click", closeSimulator);
  modalBackdrop.addEventListener("click", (ev) => {
    if (ev.target === modalBackdrop) closeSimulator();
  });
  simSpeakBtn.addEventListener("click", () => {
    if (currentSimEntry) speakText(currentSimEntry.dpeQuestion);
  });
  simTimerBtn.addEventListener("click", startCountdown);
  simRevealBtn.addEventListener("click", () => {
    stopCountdown();
    simCountdownBox.classList.add("hidden");
    simDebrief.classList.remove("hidden");
    if (currentSimEntry) {
      track("web_dpe_drill_revealed", {
        acs_code: currentSimEntry.code,
        cert: currentSimEntry.cert,
        via: "button",
      });
    }
  });

  // Support deep links ?codes=PA.I.B.K1,PA.I.E.K1, ?code=PA.I.B.K1, and ?cert=PPL|IR|CPL
  const params = new URLSearchParams(window.location.search);
  const urlCodes = params.get("codes") || params.get("code");
  if (urlCodes) {
    aktrInput.value = urlCodes;
    runDecode("url");
  }
  const urlCert = (params.get("cert") || "").toUpperCase();
  if (["PPL", "IR", "CPL"].includes(urlCert)) {
    activeCert = urlCert;
    for (const p of certPills.querySelectorAll(".pill")) {
      p.classList.toggle("active", p.dataset.cert === urlCert);
    }
  }
  runSearch();
})();
