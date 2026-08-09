#!/usr/bin/env python3
"""Validate every per-city JSON record against schema.py rules.

Usage: python3 pipeline/validate.py
Exits non-zero if any record fails validation, printing a per-city report.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from schema import validate_city_record  # noqa: E402

DATA_DIR = Path(__file__).parent.parent / "data" / "cities"


def main() -> int:
    records = sorted(DATA_DIR.glob("*.json"))
    if not records:
        print(f"No city records found in {DATA_DIR}")
        return 1

    exit_code = 0
    for path in records:
        record = json.loads(path.read_text())
        problems = validate_city_record(record)
        status = "OK" if not problems else "FAIL"
        print(f"[{status}] {path.stem}")
        for p in problems:
            print(f"    - {p}")
            exit_code = 1
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
