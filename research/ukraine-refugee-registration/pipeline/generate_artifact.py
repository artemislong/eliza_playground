#!/usr/bin/env python3
"""Generate a standalone, styled HTML artifact from data/federal.json + data/cities/*.json.

Usage: python3 pipeline/generate_artifact.py [output_path]
Defaults to writing next to the script's repo root at report/artifact.html.
"""
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"


def load_cities() -> list[dict]:
    records = [json.load(open(p)) for p in sorted((DATA_DIR / "cities").glob("*.json"))]
    records.sort(key=lambda r: r["population"], reverse=True)
    return records


def esc(s) -> str:
    return html.escape(str(s)) if s is not None else ""


CONF_META = {
    "high": ("confirmed", "good"),
    "medium": ("partly verified", "warn"),
    "low": ("unverified", "risk"),
}


def confidence_class(record: dict) -> tuple[str, str]:
    conf = record.get("verification", {}).get("confidence", "")
    key = "high" if conf.startswith("high") else "medium" if conf.startswith("medium") or conf.startswith("medium-high") else "low"
    return CONF_META[key]


def render_fact_row(label: str, block: dict, url_key: str = "url") -> str:
    if not block:
        return f'<div class="fact"><span class="fact-label">{esc(label)}</span><span class="fact-value muted">not found</span></div>'
    name = block.get("name", "")
    url = block.get(url_key, "")
    notes = block.get("notes", "")
    parts = [f'<div class="fact">', f'<span class="fact-label">{esc(label)}</span>']
    if url:
        display = name or url
        parts.append(f'<a class="fact-link" href="{esc(url)}" target="_blank" rel="noopener">{esc(display)} <span aria-hidden="true">&#8599;</span></a>')
    elif name:
        parts.append(f'<span class="fact-value">{esc(name)}</span>')
    if notes:
        parts.append(f'<p class="fact-note">{esc(notes)}</p>')
    parts.append("</div>")
    return "".join(parts)


def render_city_card(record: dict) -> str:
    conf_label, conf_class = confidence_class(record)
    v = record.get("verification", {})
    caveats = v.get("caveats", "")
    card = [f'<article class="city-card conf-{conf_class}">']
    card.append('<header class="city-card-head">')
    card.append(f'<h3>{esc(record["city"])}</h3>')
    card.append('<div class="city-meta">')
    card.append(f'<span class="stat">{record["population"]:,} residents</span>')
    card.append(f'<span class="dot" aria-hidden="true">&middot;</span>')
    card.append(f'<span class="stat">{esc(record["state"])}</span>')
    card.append('</div>')
    card.append(f'<span class="badge badge-{conf_class}">{esc(conf_label)}</span>')
    card.append('</header>')

    card.append('<div class="city-facts">')
    card.append(render_fact_row("Immigration office", record.get("auslanderbehorde")))
    card.append(render_fact_row("Address registration", record.get("burgeramt_anmeldung")))
    card.append(render_fact_row("Jobcenter / benefits", record.get("jobcenter")))
    card.append('</div>')

    if record.get("city_ukraine_info_page"):
        card.append(f'<a class="hub-link" href="{esc(record["city_ukraine_info_page"])}" target="_blank" rel="noopener">City Ukraine info hub <span aria-hidden="true">&#8599;</span></a>')

    if caveats:
        card.append(f'<p class="caveat"><span class="caveat-label">Verify before use</span>{esc(caveats)}</p>')

    card.append(f'<footer class="city-card-foot">Verified {esc(v.get("verified_date", "?"))}</footer>')
    card.append('</article>')
    return "".join(card)


TEMPLATE = """<!doctype html>
<title>Ukraine Refugee Registration — Germany</title>
<style>
{css}
</style>
<div class="page">
  <header class="masthead">
    <p class="eyebrow">Reference dossier &middot; research date {research_date}</p>
    <h1>Registering for temporary protection in Germany</h1>
    <p class="lede">Requirements and benefits under &sect;24 AufenthG, for the 18 German cities at or above Bielefeld's population &mdash; from Bielefeld itself up through Berlin. Built for a Ukrainian citizen with no prior German residence.</p>
    <p class="source-note">Sources: official <code>.de</code> government domains only (city, state and federal portals). Every fact below links to where it came from.</p>
  </header>

  <section class="legend" aria-label="Confidence legend">
    <span class="badge badge-good">confirmed</span><span class="legend-text">page fetched and read directly</span>
    <span class="badge badge-warn">partly verified</span><span class="legend-text">some facts via search snippet, or minor gaps</span>
    <span class="badge badge-risk">unverified</span><span class="legend-text">site blocked automated access &mdash; confirm in a browser</span>
  </section>

  <section class="federal" aria-label="Federal framework">
    <h2>The federal framework <span class="applies">applies in every city below</span></h2>
    <div class="federal-grid">
      <div class="federal-fact">
        <h3>Legal basis</h3>
        <p>&sect;24 AufenthG (temporary protection), implementing the EU Temporary Protection Directive. Applies to Ukrainian nationals resident in Ukraine before 24 Feb 2022, and their family members.</p>
      </div>
      <div class="federal-fact">
        <h3>Current validity</h3>
        <p>Permits valid on 1 Feb 2026 are <strong>automatically extended to 4 March 2027</strong> &mdash; no application, no Ausl&auml;nderbeh&ouml;rde visit needed.</p>
      </div>
      <div class="federal-fact">
        <h3>Registration</h3>
        <p>Report in person to the local Ausl&auml;nderbeh&ouml;rde for your place of stay; you'll receive an Ankunftsnachweis, Fiktionsbescheinigung, or Anlaufbescheinigung while the permit is processed.</p>
      </div>
      <div class="federal-fact">
        <h3>Labor market</h3>
        <p>Immediate, unrestricted access once the permit or Fiktionsbescheinigung is issued &mdash; no separate work permit.</p>
      </div>
      <div class="federal-fact">
        <h3>Health insurance</h3>
        <p>Full statutory health insurance (GKV) coverage for the duration of recognized residence, same terms as German members.</p>
      </div>
      <div class="federal-fact">
        <h3>Child benefit</h3>
        <p>Kindergeld, Elterngeld, Kinderzuschlag and Unterhaltsvorschuss available under conditions. Kindergeld is &euro;259/month per child from 1 Jan 2026.</p>
      </div>
    </div>

    <div class="advisory">
      <h3>Cash benefits &mdash; still changing, verify before relying on this</h3>
      <p>Two federal reforms were moving through the legislature as of this research:</p>
      <ol>
        <li><strong>Arrived before 1 April 2025:</strong> Grundsicherung f&uuml;r Arbeitsuchende (formerly &ldquo;B&uuml;rgergeld&rdquo;, SGB II) via the local Jobcenter &mdash; same terms as German citizens.</li>
        <li><strong>Arrived after 1 April 2025:</strong> a proposed law (Leistungsrechtsanpassungsgesetz, cabinet-approved 19 Nov 2025) would move this group onto the lower Asylbewerberleistungsgesetz rate (~20% less). <strong>Not confirmed final</strong> as of the sources found &mdash; reported as still contested in the Bundesrat, with the planned 1 July 2026 start date in doubt.</li>
      </ol>
      <p class="advisory-action">Check current status: <a href="https://www.sgb2.info/DE/Service/Publikationen/Flucht/publikationen-Flucht/rechtskreiswechsel-faq-art.html" target="_blank" rel="noopener">sgb2.info Rechtskreiswechsel FAQ &#8599;</a></p>
    </div>
  </section>

  <section class="directory" aria-label="City directory">
    <div class="directory-head">
      <h2>City directory <span class="applies">sorted by population, largest first</span></h2>
      <input id="city-filter" type="search" placeholder="Filter by city or state&hellip;" aria-label="Filter cities">
    </div>
    <div class="city-grid" id="city-grid">
      {city_cards}
    </div>
  </section>

  <footer class="colophon">
    <p>Research date {research_date}. This is a reference starting point, not legal advice &mdash; German administrative practice changes often and varies by caseworker. Confirm every &ldquo;unverified&rdquo; and &ldquo;partly verified&rdquo; item directly before an appointment. Full source data: <code>data/federal.json</code> and <code>data/cities/*.json</code> in this repository.</p>
  </footer>
</div>
<script>
  var input = document.getElementById('city-filter');
  var cards = Array.prototype.slice.call(document.querySelectorAll('.city-card'));
  input.addEventListener('input', function () {{
    var q = input.value.trim().toLowerCase();
    cards.forEach(function (card) {{
      var text = card.textContent.toLowerCase();
      card.style.display = text.indexOf(q) !== -1 ? '' : 'none';
    }});
  }});
</script>
"""

CSS = """
:root {
  --paper: #eff1ee;
  --surface: #ffffff;
  --surface-2: #e4e7e2;
  --ink: #1b2430;
  --ink-soft: #52606b;
  --accent: #33578c;
  --accent-soft: #dce6f2;
  --good: #2f7a4f;
  --good-soft: #dff0e4;
  --warn: #a8721f;
  --warn-soft: #f3e7d2;
  --risk: #b14a3b;
  --risk-soft: #f4e0db;
  --line: #d7dad3;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --paper: #14181c;
    --surface: #1b2126;
    --surface-2: #232a30;
    --ink: #e7eaee;
    --ink-soft: #a8b1ba;
    --accent: #8fb2df;
    --accent-soft: #24344a;
    --good: #7ecda0;
    --good-soft: #1d3226;
    --warn: #e0b465;
    --warn-soft: #3a2e17;
    --risk: #e69185;
    --risk-soft: #3b211d;
    --line: #2c333a;
  }
}
:root[data-theme="dark"] {
  --paper: #14181c;
  --surface: #1b2126;
  --surface-2: #232a30;
  --ink: #e7eaee;
  --ink-soft: #a8b1ba;
  --accent: #8fb2df;
  --accent-soft: #24344a;
  --good: #7ecda0;
  --good-soft: #1d3226;
  --warn: #e0b465;
  --warn-soft: #3a2e17;
  --risk: #e69185;
  --risk-soft: #3b211d;
  --line: #2c333a;
}

* { box-sizing: border-box; }
html { color-scheme: light dark; }
body {
  background: var(--paper);
  color: var(--ink);
  margin: 0;
  font-family: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  line-height: 1.55;
}
.page { max-width: 1180px; margin: 0 auto; padding: clamp(1.5rem, 4vw, 3.5rem) clamp(1.25rem, 4vw, 2.5rem) 4rem; }

h1, h2, h3 {
  font-family: "Iowan Old Style", "Sitka Text", Georgia, "Times New Roman", serif;
  color: var(--ink);
  text-wrap: balance;
  font-weight: 600;
  margin: 0;
}

.masthead { max-width: 62ch; }
.eyebrow {
  font-family: ui-monospace, "SF Mono", "Cascadia Code", "Roboto Mono", monospace;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  font-size: 0.72rem;
  color: var(--accent);
  margin: 0 0 0.75rem;
}
h1 { font-size: clamp(1.9rem, 3.2vw, 2.6rem); line-height: 1.15; }
.lede { font-size: 1.05rem; color: var(--ink-soft); margin: 0.9rem 0 0.6rem; max-width: 60ch; }
.source-note { font-size: 0.85rem; color: var(--ink-soft); margin: 0; }
.source-note code { font-family: ui-monospace, "SF Mono", monospace; }

.legend {
  display: flex; flex-wrap: wrap; align-items: center; gap: 0.5rem 0.9rem;
  margin: 2rem 0; padding: 0.85rem 1.1rem;
  background: var(--surface); border: 1px solid var(--line); border-radius: 10px;
  font-size: 0.85rem;
}
.legend-text { color: var(--ink-soft); margin-right: 0.6rem; }

.badge {
  display: inline-flex; align-items: center; font-family: ui-monospace, "SF Mono", monospace;
  font-size: 0.7rem; letter-spacing: 0.02em; padding: 0.2rem 0.55rem; border-radius: 999px;
  white-space: nowrap;
}
.badge-good { background: var(--good-soft); color: var(--good); }
.badge-warn { background: var(--warn-soft); color: var(--warn); }
.badge-risk { background: var(--risk-soft); color: var(--risk); }

.federal { margin: 2.5rem 0; }
h2 { font-size: 1.5rem; display: flex; align-items: baseline; gap: 0.6rem; flex-wrap: wrap; }
.applies { font-family: -apple-system, sans-serif; font-weight: 400; font-size: 0.8rem; color: var(--ink-soft); }

.federal-grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 1px; background: var(--line);
  border: 1px solid var(--line); border-radius: 12px; overflow: hidden;
  margin-top: 1.1rem;
}
.federal-fact { background: var(--surface); padding: 1.1rem 1.2rem; }
.federal-fact h3 {
  font-family: -apple-system, sans-serif; font-weight: 600; font-size: 0.82rem;
  text-transform: uppercase; letter-spacing: 0.04em; color: var(--accent); margin-bottom: 0.4rem;
}
.federal-fact p { margin: 0; font-size: 0.92rem; color: var(--ink); }

.advisory {
  margin-top: 1.4rem; padding: 1.2rem 1.4rem; border-radius: 12px;
  background: var(--warn-soft); border: 1px solid color-mix(in srgb, var(--warn) 35%, var(--warn-soft));
}
.advisory h3 { font-family: -apple-system, sans-serif; font-size: 1rem; color: var(--warn); margin: 0 0 0.5rem; }
.advisory p { margin: 0.4rem 0; font-size: 0.92rem; }
.advisory ol { margin: 0.6rem 0; padding-left: 1.3rem; font-size: 0.92rem; }
.advisory li { margin-bottom: 0.5rem; }
.advisory-action a { color: var(--accent); font-weight: 600; }

.directory { margin-top: 2.8rem; }
.directory-head {
  display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 1rem;
  margin-bottom: 1.2rem;
}
#city-filter {
  font-family: inherit; font-size: 0.9rem; padding: 0.5rem 0.85rem;
  border: 1px solid var(--line); border-radius: 8px; background: var(--surface); color: var(--ink);
  min-width: 220px;
}
#city-filter:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }

.city-grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 1.1rem;
}
.city-card {
  background: var(--surface); border: 1px solid var(--line); border-left: 4px solid var(--line);
  border-radius: 10px; padding: 1.15rem 1.25rem 1rem; display: flex; flex-direction: column; gap: 0.7rem;
}
.city-card.conf-good { border-left-color: var(--good); }
.city-card.conf-warn { border-left-color: var(--warn); }
.city-card.conf-risk { border-left-color: var(--risk); }

.city-card-head { display: flex; flex-direction: column; gap: 0.3rem; position: relative; }
.city-card-head h3 { font-size: 1.2rem; padding-right: 5.5rem; }
.city-card-head .badge { position: absolute; top: 0.1rem; right: 0; }
.city-meta { font-family: ui-monospace, "SF Mono", "Cascadia Code", monospace; font-variant-numeric: tabular-nums; font-size: 0.78rem; color: var(--ink-soft); }
.city-meta .dot { margin: 0 0.35rem; }

.city-facts { display: flex; flex-direction: column; gap: 0.65rem; }
.fact { font-size: 0.86rem; }
.fact-label {
  display: block; font-family: -apple-system, sans-serif; font-weight: 600; font-size: 0.72rem;
  text-transform: uppercase; letter-spacing: 0.04em; color: var(--ink-soft); margin-bottom: 0.15rem;
}
.fact-value { color: var(--ink); }
.fact-link { color: var(--accent); text-decoration: none; font-weight: 500; word-break: break-word; }
.fact-link:hover { text-decoration: underline; }
.fact-note { margin: 0.25rem 0 0; color: var(--ink-soft); font-size: 0.82rem; }
.muted { color: var(--ink-soft); }

.hub-link {
  align-self: flex-start; font-size: 0.8rem; color: var(--accent); text-decoration: none;
  border-top: 1px solid var(--line); padding-top: 0.6rem; width: 100%;
}
.hub-link:hover { text-decoration: underline; }

.caveat {
  margin: 0; font-size: 0.8rem; color: var(--ink-soft); background: var(--surface-2);
  border-radius: 8px; padding: 0.6rem 0.75rem;
}
.caveat-label {
  display: block; font-family: ui-monospace, "SF Mono", monospace; text-transform: uppercase;
  letter-spacing: 0.04em; font-size: 0.65rem; color: var(--risk); margin-bottom: 0.25rem;
}

.city-card-foot {
  font-family: ui-monospace, "SF Mono", monospace; font-size: 0.7rem; color: var(--ink-soft);
  border-top: 1px solid var(--line); padding-top: 0.55rem; margin-top: auto;
}

.colophon { margin-top: 3rem; padding-top: 1.4rem; border-top: 1px solid var(--line); }
.colophon p { font-size: 0.8rem; color: var(--ink-soft); max-width: 75ch; }
.colophon code { font-family: ui-monospace, "SF Mono", monospace; }

@media (max-width: 560px) {
  .city-card-head h3 { padding-right: 0; }
  .city-card-head .badge { position: static; align-self: flex-start; }
}
"""


def main() -> None:
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "report" / "artifact.html"
    federal = json.load(open(DATA_DIR / "federal.json"))
    cities = load_cities()
    cards_html = "\n".join(render_city_card(c) for c in cities)
    html_out = TEMPLATE.format(css=CSS, research_date=federal["_meta"]["research_date"], city_cards=cards_html)
    out_path.write_text(html_out)
    print(f"Wrote {out_path} ({len(cities)} cities)")


if __name__ == "__main__":
    main()
