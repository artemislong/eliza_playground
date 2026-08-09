"""Schema and validation rules for the per-city Ukraine-refugee-registration dataset.

A city record is "trustworthy enough to publish" only if every officeblock
(auslanderbehorde / burgeramt_anmeldung / jobcenter) that is present cites an
official .de government source, and the record carries a verification date.
This does not fetch anything itself - it only validates data already collected
by research (see pipeline/README.md for how records get populated).
"""
from __future__ import annotations

REQUIRED_TOP_LEVEL_FIELDS = ["city", "state", "population", "population_source", "verification"]

OFFICIAL_DOMAIN_ALLOWLIST_SUFFIXES = (
    ".bund.de",
    "bamf.de",
    "germany4ukraine.de",
    "arbeitsagentur.de",
    "jobcenter.digital",
    "gesetze-im-internet.de",
    "bundesrat.de",
    "bundestag.de",
    "sgb2.info",
)
# Any *.<city-name>.de style city domain, or a jobcenter-<city>.de style municipal
# Optionskommune Jobcenter domain, is also accepted - checked structurally, not by
# a fixed list, since there are 18+ cities. See is_acceptable_official_source().


def is_acceptable_official_source(url: str, official_domain_flag: bool) -> bool:
    """Best-effort check that a URL is a plausible official government source.

    This is a heuristic gate for the pipeline, not a legal determination -
    every source should still be spot-checked by a human before being relied on.
    A record's own `official_domain: true` flag (set by the researcher who found
    and read the page) is trusted here rather than re-deriving it from the city
    name, since German municipal domains rarely match the English city name
    (e.g. Cologne -> stadt-koeln.de, Munich -> stadt.muenchen.de).
    """
    if not url or not url.startswith("https://"):
        return False
    host = url.split("/")[2].lower()
    if any(host.endswith(suf) or suf.lstrip(".") in host for suf in OFFICIAL_DOMAIN_ALLOWLIST_SUFFIXES):
        return True
    if host.endswith(".de") and official_domain_flag:
        return True
    return False


def validate_city_record(record: dict) -> list[str]:
    """Return a list of validation problems (empty list = passes)."""
    problems = []
    for field in REQUIRED_TOP_LEVEL_FIELDS:
        if field not in record:
            problems.append(f"missing required field: {field}")

    if "verification" in record:
        v = record["verification"]
        if "verified_date" not in v:
            problems.append("verification.verified_date is required")

    for block_name in ("auslanderbehorde", "burgeramt_anmeldung", "jobcenter"):
        block = record.get(block_name)
        if not block:
            problems.append(f"missing office block: {block_name} (mark explicitly as 'not found' instead of omitting)")
            continue
        url = block.get("url")
        if not url:
            problems.append(f"{block_name}.url is missing")
            continue
        if not is_acceptable_official_source(url, block.get("official_domain", False)):
            problems.append(
                f"{block_name}.url is not on the official-domain allowlist and lacks an official_domain:true flag: {url}"
            )

    return problems
