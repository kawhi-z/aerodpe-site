#!/usr/bin/env python3
"""Generate certificate hubs, 22 high-fail curated ACS guide pages, sitemap, robots, and llms.txt for aerodpe.krisfun.com."""

from __future__ import annotations

import html
import json
import re
from collections import defaultdict
from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = SITE_DIR / "data" / "acs-index.json"
INDEX_HTML = SITE_DIR / "index.html"
DOMAIN = "https://aerodpe.krisfun.com"
APP_STORE_URL = "https://apps.apple.com/app/id6842347972"
TODAY = "2026-12-08"

CERT_CONFIG = {
    "PPL": {
        "slug": "ppl-aktr-codes",
        "title_name": "Private Pilot (PPL)",
        "acs_doc": "FAA-S-ACS-6C",
        "prefix": "PA",
        "h1": "Private Pilot (PPL) FAA AKTR Codes — ACS-6C Guide",
        "meta_title": "Private Pilot (PPL) AKTR Codes & Checkride Oral Traps — FAA-S-ACS-6C | DPE True",
        "meta_desc": "Browse all 1,192 Private Pilot Airplane (PA / ACS-6C) AKTR codes by Area & Task, plus in-depth DPE oral exam traps for 91.213 inop equipment, 61.113 pro-rata, Class Bravo, and aft CG.",
        "lead": "Every missed Private Pilot Airplane (PAR) written code maps to FAA-S-ACS-6C. Review all 1,192 official Knowledge, Risk Management, and Skill elements by Area & Task before your DPE checkride oral.",
        "faqs": [
            (
                "What are the most frequently missed Private Pilot AKTR codes on checkride day?",
                "Examiners routinely focus oral cross-examination on PA.I.B.K1 (14 CFR § 91.213 inoperative equipment without an MEL), PA.I.A.K1 (§ 61.113 pro-rata expense sharing & common purpose), PA.I.E.K1 (Class Bravo 3-COC visibility/cloud minimums), and PA.I.F.K1 (Aft vs Forward CG effects).",
            ),
            (
                "How many ACS elements are in FAA-S-ACS-6C for Private Pilot Airplane?",
                "Our index covers all 1,192 Private Pilot Airplane ACS elements across Preflight Preparation through Postflight Procedures, including sub-elements like PA.I.B.K1a through PA.I.C.K3l.",
            ),
            (
                "Can I scan or paste messy text from my PSI Private Pilot AKTR sheet?",
                "Yes. Open the interactive decoder with ?cert=PPL or paste directly on the homepage—typos like PA.1.B.K1 or PA,I,E,K1 are repaired client-side automatically.",
            ),
        ],
    },
    "IR": {
        "slug": "instrument-aktr-codes",
        "title_name": "Instrument Rating (IR)",
        "acs_doc": "FAA-S-ACS-8C",
        "prefix": "IR",
        "h1": "Instrument Rating (IR) FAA AKTR Codes — ACS-8C Guide",
        "meta_title": "Instrument Rating (IR) AKTR Codes & IFR Oral Traps — FAA-S-ACS-8C | DPE True",
        "meta_desc": "Explore all 338 Instrument Rating Airplane (IR / ACS-8C) AKTR codes plus DPE checkride breakdowns for 61.57(c) currency, 1-2-3 alternate rule (91.169), IFR fuel reserves, and 91.175 minimums.",
        "lead": "Decode Instrument Rating Airplane (IRA) AKTR codes under FAA-S-ACS-8C. Master IFR currency, alternates, lost-comms/clearance rules, and approach-light visual references before facing your CFII/DPE.",
        "faqs": [
            (
                "Which Instrument Rating AKTR codes trip up IFR checkride applicants most often?",
                "High-fail IFR oral codes include IR.I.B.K1 (14 CFR § 91.169 1-2-3 alternate airport rule), IR.I.B.K2 (§ 91.167 IFR alternate fuel reserves + 45 minutes), IR.I.A.K1 (§ 61.57(c) 6-calendar-month currency), and IR.V.B.K1 (§ 91.175(c) descending below DA/MDA with approach lights vs red terminating bars).",
            ),
            (
                "Why are there 338 elements in Instrument ACS-8C compared to PPL?",
                "Instrument Rating focuses tightly on IFR flight planning, clearances, navigation systems, holding, and instrument approaches while assuming baseline Private Pilot airmanship.",
            ),
            (
                "How do I drill missed IR codes out loud before checkride day?",
                "Click Practice Out Loud on any IR element or paste all of your IRA AKTR codes into the DPE True Decoder to rehearse rapid rule -> number -> scenario callouts.",
            ),
        ],
    },
    "CPL": {
        "slug": "commercial-aktr-codes",
        "title_name": "Commercial Pilot (CPL)",
        "acs_doc": "FAA-S-ACS-7B",
        "prefix": "CA",
        "h1": "Commercial Pilot (CPL) FAA AKTR Codes — ACS-7B Guide",
        "meta_title": "Commercial Pilot (CPL) AKTR Codes & Oral Traps — FAA-S-ACS-7B | DPE True",
        "meta_desc": "Inspect all 1,192 Commercial Pilot Airplane (CA / ACS-7B) AKTR codes and deep DPE guides covering Part 119 holding-out privileges (CA.I.A.K1), 100-hour inspection rules (CA.I.B.K1), and high-altitude pressurization.",
        "lead": "Every missed Commercial Pilot Airplane (CAX) knowledge test code maps to FAA-S-ACS-7B. Review all 1,192 Commercial ACS elements, holding-out traps, and commercial maintenance distinctions.",
        "faqs": [
            (
                "What is the #1 oral trap in Commercial Pilot checkrides?",
                "CA.I.A.K1 (14 CFR § 61.133 & Part 119): holding out to the public to transport persons or property when your friend buys or leases the airplane—acting as an illegal Part 135/119 commercial operator without an Air Carrier Certificate.",
            ),
            (
                "How does Commercial Pilot airworthiness differ from Private Pilot in ACS-7B?",
                "Commercial checkrides probe CA.I.B.K1 heavily on 14 CFR § 91.409(b) 100-hour inspection requirements for flight instruction vs aircraft carried for hire, including when the 10-hour overfly allowance applies.",
            ),
            (
                "Are all 1,192 CA.* codes indexed in the free DPE True decoder?",
                "Yes. Every Knowledge, Risk Management, and Skill statement from FAA-S-ACS-7B is searchable by code, CFR section, or topic.",
            ),
        ],
    },
}


def slugify_code(code: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", code.strip().lower()).strip("-")


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def render_head(
    *,
    rel_root: str,
    title: str,
    description: str,
    canonical_url: str,
    og_title: str,
    og_desc: str,
    json_ld_obj: dict,
) -> str:
    ld_json = json.dumps(json_ld_obj, ensure_ascii=False, indent=2)
    return f"""<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="theme-color" content="#070d18" />
  <meta name="apple-itunes-app" content="app-id=6842347972" />
  <link rel="canonical" href="{esc(canonical_url)}" />
  <link rel="icon" type="image/png" href="{rel_root}app-icon.png" />
  <link rel="apple-touch-icon" href="{rel_root}app-icon.png" />

  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="DPE True" />
  <meta property="og:url" content="{esc(canonical_url)}" />
  <meta property="og:title" content="{esc(og_title)}" />
  <meta property="og:description" content="{esc(og_desc)}" />
  <meta property="og:image" content="{DOMAIN}/og-card.png" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(og_title)}" />
  <meta name="twitter:description" content="{esc(og_desc)}" />
  <meta name="twitter:image" content="{DOMAIN}/og-card.png" />

  <script type="application/ld+json">
{ld_json}
  </script>
  <link rel="stylesheet" href="{rel_root}styles.css" />
  <script src="{rel_root}analytics.js"></script>
</head>"""


def render_topbar(rel_root: str) -> str:
    return f"""    <header class="topbar">
      <a class="brand" href="{rel_root}">
        <img src="{rel_root}app-icon.png" alt="DPE True Icon" />
        <div>
          <div class="brand-name">DPE True</div>
          <div class="brand-tag">FAA AKTR &amp; CHECKRIDE ORAL PREP</div>
        </div>
      </a>
      <div class="nav-actions">
        <a class="btn btn-ghost" href="{rel_root}">AKTR Decoder</a>
        <a class="btn btn-ghost" href="{rel_root}ppl-aktr-codes/">PPL Hub</a>
        <a class="btn btn-ghost" href="{rel_root}instrument-aktr-codes/">IR Hub</a>
        <a class="btn btn-ghost" href="{rel_root}commercial-aktr-codes/">CPL Hub</a>
        <a class="btn btn-primary" href="{APP_STORE_URL}" target="_blank" rel="noopener">
          Get DPE True on iOS App Store →
        </a>
      </div>
    </header>"""


def render_footer(rel_root: str) -> str:
    return f"""    <footer>
      <div>DPE True (formerly AeroDPE) is an independent FAA checkride study simulator and is not affiliated with the FAA or PSI Services.</div>
      <div style="display:flex;gap:14px;flex-wrap:wrap;">
        <a href="{rel_root}ppl-aktr-codes/">PPL ACS-6C</a>
        <a href="{rel_root}instrument-aktr-codes/">IR ACS-8C</a>
        <a href="{rel_root}commercial-aktr-codes/">CPL ACS-7B</a>
        <a href="https://truedpe.krisfun.com/support" target="_blank" rel="noopener">Support</a>
        <a href="https://truedpe.krisfun.com/privacy" target="_blank" rel="noopener">Privacy</a>
        <a href="https://truedpe.krisfun.com/terms" target="_blank" rel="noopener">Terms</a>
        <a href="{APP_STORE_URL}" target="_blank" rel="noopener">App Store (ID: 6842347972)</a>
      </div>
    </footer>"""


def render_sticky_cta_bar(context_label: str = "Practice FAA Oral Checkride") -> str:
    return f"""  <div class="sticky-cta-bar no-print" role="region" aria-label="DPE True App Download">
    <div class="sticky-cta-inner">
      <div class="sticky-cta-text">
        <strong>{esc(context_label)}</strong>
        <span>DPE True — Voice AI FAA Checkride Examiner · Free iOS Practice</span>
      </div>
      <div class="sticky-cta-actions">
        <a class="btn btn-amber" href="{APP_STORE_URL}" target="_blank" rel="noopener">Practice Free on iPhone →</a>
        <button class="sticky-cta-dismiss" type="button" aria-label="Dismiss App Store bar">×</button>
      </div>
    </div>
  </div>"""


def inject_home_hubs(items: list[dict], curated_items: list[dict]) -> None:
    counts = defaultdict(int)
    for x in items:
        counts[x["cert"]] += 1

    hub_cards = []
    for cert, cfg in CERT_CONFIG.items():
        cur_count = sum(1 for c in curated_items if c["cert"] == cert)
        hub_cards.append(
            f"""        <a class="hub-card" href="{cfg['slug']}/">
          <div class="badge-cert mono">{esc(cfg['acs_doc'])} · {counts[cert]:,} ELEMENTS</div>
          <h3>{esc(cfg['title_name'])} AKTR Guide →</h3>
          <p>{esc(cfg['lead'][:145])}… ({cur_count} high-fail DPE breakdowns)</p>
        </a>"""
        )

    trap_pills = []
    for c in curated_items:
        slug = slugify_code(c["code"])
        trap_pills.append(
            f'        <a class="trap-link-pill" href="acs/{slug}/"><code>{esc(c["code"])}</code><span>{esc(c["taskName"])}</span></a>'
        )

    block = f"""<!-- SEO_HUBS_START -->
    <section class="panel no-print" id="seoBrowsePanel" aria-labelledby="browseTitle">
      <div class="panel-head">
        <h2 class="panel-title" id="browseTitle">Browse Official FAA ACS Certificate Hubs &amp; High-Fail DPE Traps</h2>
        <span class="meta-line" style="margin:0;">Direct deep dives by rating &amp; examiner favorite cross-exam questions</span>
      </div>
      <div class="hub-grid">
{chr(10).join(hub_cards)}
      </div>
      <div class="meta-line" style="margin:8px 0 4px;">Top {len(curated_items)} High-Fail Checkride Oral Traps (Full CFR Breakdown + Answer Key):</div>
      <div class="trap-pill-grid">
{chr(10).join(trap_pills)}
      </div>
    </section>
    <!-- SEO_HUBS_END -->"""

    src = INDEX_HTML.read_text(encoding="utf-8")
    pattern = re.compile(r"<!-- SEO_HUBS_START -->.*?<!-- SEO_HUBS_END -->", re.S)
    if not pattern.search(src):
        raise SystemExit("Could not find SEO_HUBS markers in index.html")
    updated = pattern.sub(block, src, count=1)
    INDEX_HTML.write_text(updated, encoding="utf-8")


def build_cert_hubs(items: list[dict], curated_items: list[dict]) -> list[str]:
    urls: list[str] = []
    for cert, cfg in CERT_CONFIG.items():
        cert_items = [x for x in items if x["cert"] == cert]
        cert_curated = [x for x in curated_items if x["cert"] == cert]

        # Group by (areaId, areaName, taskId, taskName) preserving file order
        task_groups: dict[tuple[str, str, str, str], list[dict]] = defaultdict(list)
        for x in cert_items:
            task_groups[(x["areaId"], x["areaName"], x["taskId"], x["taskName"])].append(x)

        rows_html = []
        for (area_id, area_name, task_id, task_name), grp in task_groups.items():
            samples = ", ".join(g["code"] for g in grp[:3])
            rows_html.append(
                f"""            <tr>
              <td class="mono">{esc(area_id)}.{esc(task_id)}</td>
              <td>{esc(area_name)} → <strong>{esc(task_name)}</strong></td>
              <td class="mono">{len(grp)}</td>
              <td class="mono">{esc(samples)}</td>
            </tr>"""
            )

        trap_cards = []
        for c in cert_curated:
            slug = slugify_code(c["code"])
            trap_cards.append(
                f"""        <article class="code-card curated">
          <div class="code-head">
            <div class="code-badges">
              <span class="badge-code mono">{esc(c['code'])}</span>
              <span class="badge-cert">{esc(c['citation'])}</span>
              <span class="badge-trap">HIGH-FAIL TRAP</span>
            </div>
            <a class="btn btn-primary" href="../acs/{slug}/">Read Full DPE Guide →</a>
          </div>
          <div class="meta-line">{esc(c['areaName'])} → <strong>{esc(c['taskName'])}</strong></div>
          <p class="elem-text">{esc(c['dpeQuestion'])}</p>
        </article>"""
            )

        faq_html = []
        faq_schema = []
        for idx, (q, a) in enumerate(cfg["faqs"]):
            open_attr = " open" if idx == 0 else ""
            faq_html.append(
                f"""        <details class="faq-item"{open_attr}>
          <summary>{esc(q)}</summary>
          <p>{esc(a)}</p>
        </details>"""
            )
            faq_schema.append(
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a},
                }
            )

        canonical = f"{DOMAIN}/{cfg['slug']}/"
        urls.append(canonical)
        ld_graph = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "CollectionPage",
                    "name": cfg["meta_title"],
                    "url": canonical,
                    "description": cfg["meta_desc"],
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "FAA AKTR Decoder", "item": f"{DOMAIN}/"},
                        {"@type": "ListItem", "position": 2, "name": f"{cfg['title_name']} ({cfg['acs_doc']})", "item": canonical},
                    ],
                },
                {"@type": "FAQPage", "mainEntity": faq_schema},
            ],
        }

        head = render_head(
            rel_root="../",
            title=cfg["meta_title"],
            description=cfg["meta_desc"],
            canonical_url=canonical,
            og_title=cfg["meta_title"],
            og_desc=cfg["meta_desc"],
            json_ld_obj=ld_graph,
        )

        page_html = f"""<!doctype html>
<html lang="en">
{head}
<body>
  <div class="wrap">
{render_topbar("../")}
    <nav class="breadcrumbs" aria-label="Breadcrumb">
      <a href="../">FAA AKTR Decoder</a><span>›</span><span>{esc(cfg['title_name'])} ({esc(cfg['acs_doc'])})</span>
    </nav>

    <section class="hero">
      <div class="eyebrow">{esc(cfg['acs_doc'])} · {len(cert_items):,} OFFICIAL ELEMENTS · PREFIX {esc(cfg['prefix'])}.*</div>
      <h1>{esc(cfg['h1'])}</h1>
      <p class="lead">{esc(cfg['lead'])}</p>
      <div class="btn-row" style="margin-top:16px;">
        <a class="btn btn-primary" href="../?cert={cert}">Search &amp; Filter All {len(cert_items):,} {cert} Codes →</a>
        <a class="btn btn-amber" href="{APP_STORE_URL}" target="_blank" rel="noopener">Drill {cert} Voice Checkride in DPE True →</a>
      </div>
    </section>

    <section class="panel">
      <div class="panel-head">
        <h2 class="panel-title">High-Fail {esc(cfg['title_name'])} DPE Oral Traps ({len(cert_curated)})</h2>
      </div>
      <div class="results-grid">
{chr(10).join(trap_cards)}
      </div>
    </section>

    <section class="panel">
      <div class="panel-head">
        <h2 class="panel-title">All {len(task_groups)} Tasks in {esc(cfg['acs_doc'])} ({len(cert_items):,} Elements)</h2>
      </div>
      <div class="seo-table-wrap">
        <table class="seo-table">
          <thead>
            <tr>
              <th>Area.Task</th>
              <th>Subject</th>
              <th>Elements</th>
              <th>Sample AKTR Codes</th>
            </tr>
          </thead>
          <tbody>
{chr(10).join(rows_html)}
          </tbody>
        </table>
      </div>
    </section>

    <section class="panel">
      <div class="panel-head">
        <h2 class="panel-title">{esc(cfg['title_name'])} AKTR &amp; Checkride FAQ</h2>
      </div>
      <div class="faq-list">
{chr(10).join(faq_html)}
      </div>
    </section>

{render_footer("../")}
  </div>
{render_sticky_cta_bar(f"{cfg['title_name']} ({cfg['acs_doc']}) — Oral Prep")}
</body>
</html>
"""
        out_dir = SITE_DIR / cfg["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(page_html, encoding="utf-8")
    return urls


def build_curated_detail_pages(items: list[dict], curated_items: list[dict]) -> list[str]:
    urls: list[str] = []
    by_task: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for x in items:
        by_task[(x["cert"], x["areaId"], x["taskId"])].append(x)

    for c in curated_items:
        code = c["code"]
        slug = slugify_code(code)
        cfg = CERT_CONFIG[c["cert"]]
        canonical = f"{DOMAIN}/acs/{slug}/"
        urls.append(canonical)

        siblings = by_task[(c["cert"], c["areaId"], c["taskId"])]
        sibling_rows = []
        for s in siblings:
            marker = " <strong>(This Element)</strong>" if s["code"] == code else ""
            sibling_rows.append(
                f"""            <tr>
              <td class="mono">{esc(s['code'])}{marker}</td>
              <td class="mono">{esc(s['kind'])}</td>
              <td>{esc(s['text'])}</td>
            </tr>"""
            )

        related_links = []
        for r in curated_items:
            if r["cert"] == c["cert"] and r["code"] != code:
                r_slug = slugify_code(r["code"])
                related_links.append(
                    f'        <a class="trap-link-pill" href="../../acs/{r_slug}/"><code>{esc(r["code"])}</code><span>{esc(r["taskName"])}</span></a>'
                )

        title = f"{code} Explained — {c['taskName']} | FAA AKTR Decoder · DPE True"
        desc = (
            f"What FAA ACS code {code} ({c['certLabel']} · {c['taskName']}) means on your AKTR written score report: "
            f"{c['citation']}. Includes DPE oral question, common disapproval trap, and passing answer."
        )

        ld_graph = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Article",
                    "headline": f"{code}: {c['taskName']} ({c['citation']})",
                    "description": desc,
                    "url": canonical,
                    "dateModified": TODAY,
                    "author": {"@type": "Organization", "name": "DPE True"},
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "FAA AKTR Decoder", "item": f"{DOMAIN}/"},
                        {"@type": "ListItem", "position": 2, "name": cfg["title_name"], "item": f"{DOMAIN}/{cfg['slug']}/"},
                        {"@type": "ListItem", "position": 3, "name": code, "item": canonical},
                    ],
                },
                {
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": f"What does FAA AKTR code {code} cover?",
                            "acceptedAnswer": {
                                "@type": "Answer",
                                "text": f"{code} falls under {c['certLabel']} Area {c['areaId']} ({c['areaName']}), Task {c['taskId']} ({c['taskName']}): {c['text']} Controlling reference: {c['citation']}.",
                            },
                        },
                        {
                            "@type": "Question",
                            "name": f"How does a DPE test {code} on the checkride oral exam?",
                            "acceptedAnswer": {
                                "@type": "Answer",
                                "text": f"Sample DPE prompt: \"{c['dpeQuestion']}\" Avoid this trap: {c['failTrap']} Passing response: {c['passAnswer']}",
                            },
                        },
                    ],
                },
            ],
        }

        head = render_head(
            rel_root="../../",
            title=title,
            description=desc,
            canonical_url=canonical,
            og_title=title,
            og_desc=desc,
            json_ld_obj=ld_graph,
        )

        page_html = f"""<!doctype html>
<html lang="en">
{head}
<body>
  <div class="wrap">
{render_topbar("../../")}
    <nav class="breadcrumbs" aria-label="Breadcrumb">
      <a href="../../">FAA AKTR Decoder</a><span>›</span>
      <a href="../../{cfg['slug']}/">{esc(cfg['title_name'])} ({esc(cfg['acs_doc'])})</a><span>›</span>
      <span class="mono">{esc(code)}</span>
    </nav>

    <section class="hero">
      <div class="eyebrow">{esc(c['certLabel'].upper())} · AREA {esc(c['areaId'])} · TASK {esc(c['taskId'])} · {esc(c['citation'])}</div>
      <h1><span class="mono">{esc(code)}</span> — {esc(c['taskName'])}</h1>
      <p class="lead"><strong>Official FAA ACS Statement:</strong> {esc(c['text'])}</p>
      <div class="btn-row" style="margin-top:16px;">
        <a class="btn btn-primary" href="../../?code={esc(code)}">Drill {esc(code)} Out Loud in Decoder →</a>
        <a class="btn btn-amber" href="{APP_STORE_URL}" target="_blank" rel="noopener">Practice {esc(code)} Out Loud with AI DPE (Free) →</a>
      </div>
    </section>

    <section class="panel">
      <div class="panel-head">
        <h2 class="panel-title">DPE Oral Cross-Examination &amp; Answer Key</h2>
        <span class="badge-trap">HIGH-FAIL CHECKRIDE TRAP</span>
      </div>
      <div class="dpe-preview-box" style="font-size:16px;color:var(--ink);">
        <strong>Likely DPE Question:</strong> “{esc(c['dpeQuestion'])}”
      </div>
      <div class="debrief-card debrief-fail">
        <strong>❌ Common Disapproval Trap:</strong>
        <p style="margin:6px 0 0;">{esc(c['failTrap'])}</p>
      </div>
      <div class="debrief-card debrief-pass">
        <strong>✅ Passing FAA-Cited Answer ({esc(c['citation'])}):</strong>
        <p style="margin:6px 0 0;">{esc(c['passAnswer'])}</p>
      </div>
    </section>

    <section class="acs-cta-card no-print">
      <div class="acs-cta-card-copy">
        <div class="eyebrow">Voice Checkride Rehearsal · {esc(code)}</div>
        <h3>Say this answer out loud to an AI Examiner</h3>
        <p>Practice {esc(code)} ({esc(c['taskName'])}) under real checkride follow-up pressure in DPE True — free on iPhone before checkride day.</p>
      </div>
      <a class="btn btn-amber" href="{APP_STORE_URL}" target="_blank" rel="noopener">Try {esc(code)} Oral Exam Free →</a>
    </section>

    <section class="panel">
      <div class="panel-head">
        <h2 class="panel-title">All {len(siblings)} Official ACS Elements in Area {esc(c['areaId'])} Task {esc(c['taskId'])} ({esc(c['taskName'])})</h2>
      </div>
      <div class="seo-table-wrap">
        <table class="seo-table">
          <thead>
            <tr>
              <th>ACS Code</th>
              <th>Type</th>
              <th>Official FAA Standard</th>
            </tr>
          </thead>
          <tbody>
{chr(10).join(sibling_rows)}
          </tbody>
        </table>
      </div>
    </section>

    <section class="panel">
      <div class="panel-head">
        <h2 class="panel-title">Related {esc(cfg['title_name'])} High-Fail AKTR Guides</h2>
      </div>
      <div class="trap-pill-grid">
{chr(10).join(related_links)}
      </div>
    </section>

{render_footer("../../")}
  </div>
{render_sticky_cta_bar(f"Checkride Drill: {code} ({c['taskName']})")}
</body>
</html>
"""
        out_dir = SITE_DIR / "acs" / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(page_html, encoding="utf-8")
    return urls


def write_meta_files(all_urls: list[str], curated_items: list[dict]) -> None:
    (SITE_DIR / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n",
        encoding="utf-8",
    )

    url_entries = []
    for idx, u in enumerate(all_urls):
        prio = "1.0" if idx == 0 else ("0.9" if "-aktr-codes/" in u else "0.8")
        url_entries.append(
            f"""  <url>
    <loc>{esc(u)}</loc>
    <lastmod>{TODAY}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>{prio}</priority>
  </url>"""
        )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(url_entries)
        + "\n</urlset>\n"
    )
    (SITE_DIR / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    trap_lines = [
        f"- [{c['code']} ({c['taskName']})]({DOMAIN}/acs/{slugify_code(c['code'])}/): {c['citation']} — {c['dpeQuestion']}"
        for c in curated_items
    ]
    llms = f"""# DPE True (formerly AeroDPE) — Free FAA AKTR Code Decoder & AI Checkride Oral Prep

> Free browser-based lookup and OCR repair tool covering all 2,722 official FAA Airman Certification Standards (ACS) elements across Private Pilot (ACS-6C), Instrument Rating (ACS-8C), and Commercial Pilot (ACS-7B).

- Primary Decoder Tool: {DOMAIN}/
- iOS App Store: {APP_STORE_URL}

## Certificate Hubs
- [Private Pilot (PPL) ACS-6C Hub — 1,192 elements]({DOMAIN}/ppl-aktr-codes/)
- [Instrument Rating (IR) ACS-8C Hub — 338 elements]({DOMAIN}/instrument-aktr-codes/)
- [Commercial Pilot (CPL) ACS-7B Hub — 1,192 elements]({DOMAIN}/commercial-aktr-codes/)

## Curated High-Fail DPE Oral Traps ({len(curated_items)})
{chr(10).join(trap_lines)}
"""
    (SITE_DIR / "llms.txt").write_text(llms, encoding="utf-8")


def main() -> None:
    raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    items: list[dict] = raw["items"]
    curated_items = [x for x in items if x.get("curated") == "1"]

    inject_home_hubs(items, curated_items)
    hub_urls = build_cert_hubs(items, curated_items)
    detail_urls = build_curated_detail_pages(items, curated_items)

    all_urls = [f"{DOMAIN}/"] + hub_urls + detail_urls
    write_meta_files(all_urls, curated_items)
    print(f"Built DPE True SEO pages: total_sitemap_urls={len(all_urls)} (hubs={len(hub_urls)}, traps={len(detail_urls)})")


if __name__ == "__main__":
    main()
