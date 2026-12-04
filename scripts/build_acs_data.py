#!/usr/bin/env python3
"""Build static FAA ACS index (PPL, IR, CPL — 2,722 elements) for AeroDPE Free AKTR Decoder."""

from __future__ import annotations

import json
from pathlib import Path

RESEARCH_DIR = Path("/Volumes/Samsung/Projects/pocketdpe-re/app/research")
OUT_DIR = Path(__file__).resolve().parent.parent / "data"

SOURCES = [
    ("PPL", "Private Pilot (ACS-6C)", RESEARCH_DIR / "acs_ppl_6c.json"),
    ("IR", "Instrument Rating (ACS-8C)", RESEARCH_DIR / "acs_ir_8c.json"),
    ("CPL", "Commercial Pilot (ACS-7B)", RESEARCH_DIR / "acs_cpl_7b.json"),
]

# High-frequency DPE cross-examination traps for top missed AKTR codes
CURATED_TRAPS: dict[str, dict[str, str]] = {
    "PA.I.A.K1": {
        "citation": "14 CFR § 61.113(c) · § 61.57 · § 61.56",
        "dpe_question": "A friend asks you to fly them to Dallas for THEIR meeting and offers to pay 50% of the fuel and rental. Legal or illegal?",
        "fail_trap": "Saying 'Legal, it's a 50/50 pro-rata split' without verifying the Common Purpose test.",
        "pass_answer": "Illegal under 14 CFR § 61.113(c) unless you hold a bona fide common purpose for traveling to Dallas yourself — you cannot act as a private air taxi.",
    },
    "PA.I.A.K3": {
        "citation": "14 CFR § 61.23 · § 61.53",
        "dpe_question": "You are 28 years old with a First-Class Medical issued 14 months ago. Can you exercise Private Pilot privileges today?",
        "fail_trap": "Saying 'No, First-Class expires after 12 months' (confusing airline privileges with underlying Third-Class privileges).",
        "pass_answer": "Yes — under 14 CFR § 61.23(d), under age 40, a First-Class Medical still carries Third-Class privileges for 60 calendar months.",
    },
    "PA.I.B.K1": {
        "citation": "14 CFR § 91.213(d) · § 91.205 · § 91.409",
        "dpe_question": "Your landing light burns out before a daytime VFR cross-country and you have no MEL. Can you fly, and what 4 steps must you take?",
        "fail_trap": "Saying 'Daytime doesn't need lights' without checking KOEL, Type Certificate, ADs, or placarding INOP.",
        "pass_answer": "Under 91.213(d), verify it isn't required by VFR Day 91.205, KOEL, Type Certificate, or an AD; then deactivate/remove it, placard INOP, and make a PIC safety call.",
    },
    "PA.I.B.K2": {
        "citation": "14 CFR § 43.3(g) · Part 43 App. A(c) · § 43.9",
        "dpe_question": "Can you change your own airplane's oil and sign off the logbook, and what must that entry include?",
        "fail_trap": "Thinking any minor fix counts, or forgetting certificate number/date/description in the logbook entry.",
        "pass_answer": "Yes, if you own/operate the aircraft (not under 121/129/135). Log description of work, date, signature, certificate number, and kind of certificate per § 43.9.",
    },
    "PA.I.B.K3": {
        "citation": "14 CFR § 91.213 · § 91.403 · § 21.197",
        "dpe_question": "Your annual inspection expired yesterday and your mechanic is two airports away. How can you legally fly it there?",
        "fail_trap": "Thinking you have a 10-hour grace period like a 100-hour inspection.",
        "pass_answer": "Annuals have ZERO overfly grace period. Apply to the FSDO for a Special Flight Permit (Ferry Permit) under 14 CFR § 21.197 before departing.",
    },
    "PA.I.C.K2": {
        "citation": "FAA AIM 7-1-27 · AC 00-6B",
        "dpe_question": "A severe thunderstorm sits along your route with steep radar gradients. How far clear must you stay?",
        "fail_trap": "Saying '5 miles' or flying beneath the anvil cloud in clear air.",
        "pass_answer": "Stay at least 20 nautical miles clear of severe thunderstorms or intense echoes, and never fly beneath the anvil where hail can fall miles away.",
    },
    "PA.I.C.K3": {
        "citation": "14 CFR § 91.103 · AIM 7-1-3",
        "dpe_question": "Under 14 CFR § 91.103, what specific preflight items must you verify before a cross-country beyond the vicinity of an airport?",
        "fail_trap": "Only listing 'WKRAFT' without mentioning runway lengths and takeoff/landing distance data.",
        "pass_answer": "NWKRAFT: NOTAMs, Weather reports/forecasts, Known ATC delays, Runway lengths at intended use airports, Alternates, Fuel requirements, and Takeoff/landing distances.",
    },
    "PA.I.D.K1": {
        "citation": "FAA Pilot's Handbook (PHAK Ch. 16) · 14 CFR § 91.103",
        "dpe_question": "True airspeed vs calibrated airspeed vs groundspeed: which increases with altitude at a constant IAS, and why?",
        "fail_trap": "Confusing density decrease effects or claiming IAS changes with tailwinds.",
        "pass_answer": "True Airspeed (TAS) increases ~2% per 1,000 ft for a given IAS/CAS because air density drops; groundspeed equals TAS adjusted for headwind/tailwind.",
    },
    "PA.I.E.K1": {
        "citation": "14 CFR § 91.155 · § 91.131",
        "dpe_question": "You are VFR inside Class Bravo airspace at 4,500 ft. State your exact visibility and cloud clearance minimums.",
        "fail_trap": "Reciting 3-152 (500 below, 1,000 above, 2,000 horizontal) — that's Class C/D/E!",
        "pass_answer": "3 statute miles visibility and Clear of Clouds (3-COC) — plus an explicit ATC clearance ('Cleared into the Class Bravo airspace') before entry.",
    },
    "PA.I.E.K2": {
        "citation": "14 CFR § 91.215 · § 91.225 · AIM 3-2-3",
        "dpe_question": "Where is ADS-B Out and a Mode C transponder required without an ATC authorization?",
        "fail_trap": "Forgetting the Mode C Veil (30 NM around primary Class B airports) or above 10,000 ft MSL.",
        "pass_answer": "Class A, B, and C airspace; within the 30 NM Mode C veil around Class B; above Class B/C; and at or above 10,000 ft MSL (excluding ≤ 2,500 ft AGL).",
    },
    "PA.I.F.K1": {
        "citation": "PHAK Ch. 10 · 14 CFR § 91.9",
        "dpe_question": "Compare flying near the AFT CG limit versus the FORWARD CG limit for cruise speed, stall speed, and spin recovery.",
        "fail_trap": "Claiming aft CG stalls faster or makes spin recovery easier.",
        "pass_answer": "Aft CG gives higher cruise speed and lower stall speed (less tail-down force), but sharply reduces pitch stability and makes spin recovery much harder.",
    },
    "PA.I.F.K2": {
        "citation": "PHAK Ch. 11 · POH Sec. 5",
        "dpe_question": "On a hot, humid, high-elevation afternoon (high density altitude), what happens to takeoff roll, climb rate, and true airspeed?",
        "fail_trap": "Saying 'IAS on the airspeed indicator is lower at rotation.'",
        "pass_answer": "Takeoff distance increases and climb rate drops (thin air reduces engine power, prop thrust, and lift), while TAS at liftoff is higher even though rotation IAS stays the same.",
    },
    "PA.I.G.K1": {
        "citation": "PHAK Ch. 7 · 14 CFR § 91.205",
        "dpe_question": "Your engine-driven vacuum pump fails in flight. Which instruments immediately become unreliable, and which still work?",
        "fail_trap": "Claiming the turn coordinator runs off the vacuum pump.",
        "pass_answer": "Attitude indicator and heading indicator lose gyro suction. The turn coordinator (electric) and pitot-static instruments (ASI, altimeter, VSI) keep working.",
    },
    "PA.I.H.K1": {
        "citation": "14 CFR § 91.211 · AIM 8-1-2",
        "dpe_question": "At what cabin pressure altitudes must crew vs passengers be provided supplemental oxygen under Part 91?",
        "fail_trap": "Mixing up the 30-minute rule between 12,500 ft and 14,000 ft.",
        "pass_answer": "12,500–14,000 ft: crew after 30 minutes; >14,000 ft: crew at all times; >15,000 ft: every occupant must be provided supplemental oxygen.",
    },
    "IR.I.A.K1": {
        "citation": "14 CFR § 61.57(c) · § 61.51",
        "dpe_question": "You logged 6 approaches, holding, and tracking 5 months ago, plus 1 approach this month. Can you file IFR solo today?",
        "fail_trap": "Forgetting the 6-calendar-month lookback boundary or counting a safety pilot flight incorrectly.",
        "pass_answer": "Check 6 calendar months from today: you need 6 instrument approaches, holding procedures, and intercepting/tracking courses within the preceding 6 calendar months.",
    },
    "IR.I.B.K1": {
        "citation": "14 CFR § 91.169 · AIM 5-1-8",
        "dpe_question": "Your destination has an instrument approach, ceiling 1,800 ft overcast, 4 SM visibility +/- 1 hour of ETA. Do you need an alternate?",
        "fail_trap": "Applying 1-2-3 incorrectly (missing ceiling ≥ 2,000 ft).",
        "pass_answer": "Yes! Under the 1-2-3 rule (14 CFR § 91.169), you must list an alternate unless weather ±1 hour of ETA is at least 2,000 ft ceiling AND 3 SM visibility.",
    },
    "IR.I.B.K2": {
        "citation": "14 CFR § 91.167 · AIM 5-1-8",
        "dpe_question": "How much fuel is legally required when filing an IFR flight plan with an alternate?",
        "fail_trap": "Saying '30 minutes reserve' (that's VFR day).",
        "pass_answer": "Enough to fly to the destination, then to the alternate, plus 45 minutes thereafter at normal cruising speed.",
    },
    "IR.II.A.K1": {
        "citation": "14 CFR § 91.175(c) · AIM 5-4-20",
        "dpe_question": "At Decision Altitude on an ILS, you only see the approach light system with red terminating bars. Can you descend to 100 ft above TDZE?",
        "fail_trap": "Saying 'Yes, approach lights let you land' or confusing 100 ft above TDZE with landing without runway environment.",
        "pass_answer": "Yes — seeing ALS alone lets you descend ONLY to 100 ft above TDZE; with red terminating/side row bars (ALSF-1/2), you may continue below 100 ft only if the actual runway environment is visible.",
    },
    "IR.V.B.K1": {
        "citation": "14 CFR § 91.185 · AIM 6-4-1",
        "dpe_question": "You lose two-way radio comms in IMC while on an assigned radar vector. State the exact route and altitude rules.",
        "fail_trap": "Saying 'Hold until EFC' without remembering AVE-F priority (Assigned, Vectored, Expected, Filed).",
        "pass_answer": "Route: AVE-F (Assigned, Vectored, Expected, Filed). Altitude: MEA (Minimum, Expected, Assigned — highest of the three for each route segment).",
    },
    "CA.I.A.K1": {
        "citation": "14 CFR § 61.133 · § 119.1(e) · AC 120-12A",
        "dpe_question": "Someone hires you as a Commercial Pilot to fly them in YOUR airplane from Miami to Tampa. Legal under Part 91?",
        "fail_trap": "Saying 'Yes, I have a Commercial certificate so I can get paid.'",
        "pass_answer": "Illegal private carriage / holding out without a Part 119/135 Operating Certificate when you provide both pilot AND airplane (operational control + common carriage rules).",
    },
    "CA.I.B.K1": {
        "citation": "14 CFR § 91.205 · § 91.213 · § 91.409",
        "dpe_question": "You fly a company-owned Cessna 172 for paid sightseeing rides within 25 NM. Does it need a 100-hour inspection?",
        "fail_trap": "Confusing the 25 NM Part 119 sightseeing exception with Part 91.409 inspection exemptions.",
        "pass_answer": "Yes! Carrying any person (other than crewmember) for hire under § 91.409(b) requires a 100-hour inspection (or approved progressive/annual compliance).",
    },
    "CA.I.F.K1": {
        "citation": "PHAK Ch. 10 · 14 CFR § 91.9",
        "dpe_question": "Explain why Va (maneuvering speed) increases as aircraft weight increases.",
        "fail_trap": "Saying 'A lighter plane is structurally weaker.'",
        "pass_answer": "Heavier weight requires a higher angle of attack in level flight, closer to critical AOA — so it stalls before exceeding limit load factor at a higher airspeed.",
    },
}


def default_prompt_for(code: str, cert: str, area_name: str, task_name: str, elem_text: str) -> dict[str, str]:
    clean = elem_text.strip().rstrip(".")
    return {
        "citation": f"FAA {cert} ACS · {area_name} ({task_name})",
        "dpe_question": f'Your AKTR missed {code} ("{clean}"). Walk me through how this applies to your checkride flight today.',
        "fail_trap": "Giving a textbook definition without tying it to concrete go/no-go decision limits, aircraft limitations, or CFR citations.",
        "pass_answer": f"State the exact rule, numerical limit, or procedure for '{clean}', cite the controlling 14 CFR / AIM / POH reference, and apply it directly to your checkride aircraft.",
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items: list[dict[str, str]] = []
    counts: dict[str, int] = {}

    for cert_code, cert_label, path in SOURCES:
        raw = json.loads(path.read_text(encoding="utf-8"))
        cert_total = 0
        for area in raw:
            area_id = str(area["id"])
            area_name = str(area["name"])
            for task in area["tasks"]:
                task_id = str(task["id"])
                task_name = str(task["name"])
                for elem in task["elements"]:
                    code = str(elem["code"]).strip()
                    text = str(elem["text"]).strip()
                    kind = str(elem["kind"]).strip()
                    trap = CURATED_TRAPS.get(code) or default_prompt_for(code, cert_code, area_name, task_name, text)
                    items.append(
                        {
                            "code": code,
                            "cert": cert_code,
                            "certLabel": cert_label,
                            "areaId": area_id,
                            "areaName": area_name,
                            "taskId": task_id,
                            "taskName": task_name,
                            "kind": kind,
                            "text": text,
                            "citation": trap["citation"],
                            "dpeQuestion": trap["dpe_question"],
                            "failTrap": trap["fail_trap"],
                            "passAnswer": trap["pass_answer"],
                            "curated": "1" if code in CURATED_TRAPS else "0",
                        }
                    )
                    cert_total += 1
        counts[cert_code] = cert_total

    payload = {
        "version": "2026-12-04",
        "total": len(items),
        "counts": counts,
        "items": items,
    }
    json_path = OUT_DIR / "acs-index.json"
    js_path = OUT_DIR / "acs-data.js"
    json_text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    json_path.write_text(json_text, encoding="utf-8")
    js_path.write_text(f"window.AERODPE_ACS_DATA = {json_text};\n", encoding="utf-8")
    print(f"Built {len(items)} ACS elements ({counts}) -> {json_path} ({json_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
