# Ukrainian refugee registration & benefits — Germany

Research pipeline covering §24 AufenthG (temporary protection) registration requirements and
benefits for a Ukrainian citizen, for the 18 largest German cities (Bielefeld-population or larger:
Bielefeld itself up through Berlin). Built for a Ukrainian female applicant seeking refugee/
temporary-protection status; the legal requirements themselves do not differ by applicant sex.

Research date: 2026-08-09. Government (`.de`) sources only — see `data/federal.json` `_meta.source_policy`.

## Layout

- `data/federal.json` — nationwide legal framework, current §24 validity/extension status,
  and benefits (labor market, health insurance, cash benefits, child benefit, integration
  courses), each fact with an official source URL.
- `data/cities.json` — the 18-city list with population figures and the selection criterion.
- `data/cities/<city>.json` — one record per city: Ausländerbehörde (immigration office),
  Bürgeramt/Anmeldung (address registration), Jobcenter (benefits), city Ukraine-info hub,
  each with source URLs and a `verification` block (date, confidence, caveats).
- `pipeline/schema.py` + `pipeline/validate.py` — enforces that every office block in every
  city record cites a URL on an official-domain allowlist (or is explicitly flagged
  `official_domain: true` by the researcher who read the page) and carries a verification date.
  Run: `python3 pipeline/validate.py`
- `pipeline/generate_report.py` — regenerates `report/REPORT.md` from the JSON data.
  Run: `python3 pipeline/generate_report.py`
- `report/REPORT.md` — the human-readable deliverable.

## How this was built (and how to extend it)

City data was collected by parallel research passes (WebSearch/WebFetch against official
city, state, and federal `.de` domains, cross-checked against germany4ukraine.de/BAMF/BMAS
for anything federal). Each city record's `verification.confidence` and `fetch_status`
fields say whether a page was fetched and read directly, or only found via search-engine
snippets (some city CMSs — leipzig.de, dresden.de, frankfurt.de, wuppertal.de — blocked
direct automated fetches during this research; those records are flagged and should be
manually re-opened in a browser before being relied on for a real case).

To refresh a city: re-run the same research approach for that city, overwrite its
`data/cities/<city>.json` with a new `verified_date`, then re-run `validate.py` and
`generate_report.py`.

## Known open item as of the research date

Two overlapping German federal benefit reforms were still moving through the legislature
as of the sources found (see `data/federal.json` → `benefits.cash_benefits`):

1. The general Bürgergeld → Grundsicherung für Arbeitsuchende rename/reform — confirmed
   passed by the Bundestag (5 March 2026), effective 1 July 2026.
2. A Ukraine-specific "Rechtskreiswechsel" (Leistungsrechtsanpassungsgesetz) that would move
   refugees who arrived after 1 April 2025 from Bürgergeld/Grundsicherung onto the lower
   Asylbewerberleistungsgesetz (AsylbLG) rate — cabinet-approved 19 Nov 2025, but reported as
   still contested in the Bundesrat as of the most recent sources found (through May 2026).
   **This directly affects anyone arriving now** — confirm current status at
   https://www.sgb2.info/DE/Service/Publikationen/Flucht/publikationen-Flucht/rechtskreiswechsel-faq-art.html
   before assuming which benefit track applies.
