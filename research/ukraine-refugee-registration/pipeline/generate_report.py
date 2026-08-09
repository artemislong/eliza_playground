#!/usr/bin/env python3
"""Generate report/REPORT.md from data/federal.json + data/cities/*.json.

Usage: python3 pipeline/generate_report.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"
OUT_PATH = ROOT / "report" / "REPORT.md"


def load_cities() -> list[dict]:
    records = []
    for path in sorted((DATA_DIR / "cities").glob("*.json")):
        records.append(json.load(open(path)))
    records.sort(key=lambda r: r["population"], reverse=True)
    return records


def confidence_flag(record: dict) -> str:
    conf = record.get("verification", {}).get("confidence", "")
    if conf.startswith("high"):
        return "\U0001F7E2"  # green circle
    if conf.startswith("medium"):
        return "\U0001F7E1"  # yellow circle
    return "\U0001F534"  # red circle


def render_city_section(record: dict) -> str:
    c = record["city"]
    lines = [f"### {c} ({record['population']:,} residents, {record['state']}) {confidence_flag(record)}", ""]
    ab = record.get("auslanderbehorde", {})
    lines.append(f"- **Immigration authority (Ausländerbehörde):** [{ab.get('name', '?')}]({ab.get('url', '')})")
    if ab.get("notes"):
        lines.append(f"  - {ab['notes']}")
    ba = record.get("burgeramt_anmeldung", {})
    lines.append(f"- **Address registration (Anmeldung):** {ba.get('url', 'not found')}")
    if ba.get("notes"):
        lines.append(f"  - {ba['notes']}")
    jc = record.get("jobcenter", {})
    lines.append(f"- **Jobcenter / benefits:** [{jc.get('name', '?')}]({jc.get('url', '')})")
    if jc.get("notes"):
        lines.append(f"  - {jc['notes']}")
    if record.get("city_ukraine_info_page"):
        lines.append(f"- **City Ukraine info hub:** {record['city_ukraine_info_page']}")
    v = record.get("verification", {})
    lines.append(f"- **Verified:** {v.get('verified_date', '?')} | **Confidence:** {v.get('confidence', '?')}")
    if v.get("caveats"):
        lines.append(f"- **Caveats:** {v['caveats']}")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    federal = json.load(open(DATA_DIR / "federal.json"))
    cities = load_cities()

    out = []
    out.append("# Ukrainian Refugee Registration & Benefits — Germany (18 largest cities, Bielefeld-sized and up)")
    out.append("")
    out.append(f"Research date: {federal['_meta']['research_date']} | Sources: government (.de) domains only, per `_meta.source_policy`.")
    out.append("")
    out.append("Legend: \U0001F7E2 directly fetched & confirmed current · \U0001F7E1 partially verified / minor caveats · \U0001F534 could not be directly verified (search-snippet only / site blocked automated fetch) — always confirm \U0001F534 rows in a browser before relying on them.")
    out.append("")
    out.append("## Federal framework (applies in every city)")
    out.append("")
    out.append(f"- **Legal basis:** {federal['legal_basis']['law']}")
    out.append(f"- **Current validity:** {federal['current_validity_and_extension']['status_as_of_2026-08-09']}")
    out.append(f"- **Registration:** {federal['registration_process_generic']['steps'][0]}")
    out.append(f"- **Labor market:** {federal['benefits']['labor_market_access']['summary']}")
    out.append(f"- **Health insurance:** {federal['benefits']['health_insurance']['summary']}")
    out.append(f"- **Child benefit:** {federal['benefits']['child_benefit_kindergeld']['summary']}")
    out.append("- **Cash benefits — IMPORTANT, still changing:** " + federal["benefits"]["cash_benefits"]["IMPORTANT_2026_CHANGE_IN_PROGRESS"])
    out.append(f"  - Arrived before 1 Apr 2025: {federal['benefits']['cash_benefits']['arrivals_before_2025-04-01']}")
    out.append(f"  - Arrived after 1 Apr 2025: {federal['benefits']['cash_benefits']['arrivals_after_2025-04-01']['planned_change']}")
    out.append(f"    - Legislative status as of research date: {federal['benefits']['cash_benefits']['arrivals_after_2025-04-01']['legislative_status_as_of_2026-08-09']}")
    out.append(f"    - Check current status: {federal['benefits']['cash_benefits']['arrivals_after_2025-04-01']['authoritative_check_url']}")
    out.append("")
    out.append("Full federal-level sources and detail: see `data/federal.json`.")
    out.append("")
    out.append("---")
    out.append("")
    out.append("## Per-city requirements & contacts (sorted by population, largest first)")
    out.append("")
    for record in cities:
        out.append(render_city_section(record))

    OUT_PATH.write_text("\n".join(out))
    print(f"Wrote {OUT_PATH} ({len(cities)} cities)")


if __name__ == "__main__":
    main()
