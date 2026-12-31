#!/usr/bin/env python3
"""Validate domains.json.

Checks:
  * the file matches schema/domains.schema.json (JSON Schema draft 2020-12)
  * "added" is a real calendar date
  * no domain appears twice
  * no redundant entry: a domain whose parent domain is in the list with
    suffix match and shares at least one category

Usage:
  python scripts/validate.py [path/to/domains.json]

Exit code 0 when valid, 1 otherwise. DNS is not checked.
"""
import datetime
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schema" / "domains.schema.json"


def load(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def schema_errors(data):
    with open(SCHEMA, encoding="utf-8") as f:
        schema = json.load(f)
    validator = Draft202012Validator(schema)
    errors = []
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path)):
        where = "/".join(str(p) for p in err.absolute_path) or "<root>"
        errors.append(f"schema: at {where}: {err.message}")
    return errors


def date_errors(data):
    errors = []
    for i, rec in enumerate(data):
        value = rec["added"]
        try:
            datetime.date.fromisoformat(value)
        except ValueError:
            errors.append(f"date: record {i} ({rec['domain']}): added '{value}' is not a real date")
    return errors


def duplicate_errors(data):
    errors = []
    seen = {}
    for i, rec in enumerate(data):
        d = rec["domain"]
        if d in seen:
            errors.append(f"duplicate: record {i}: '{d}' already listed in record {seen[d]}; keep one record per domain")
        else:
            seen[d] = i
    return errors


def redundant_errors(data):
    errors = []
    by_domain = {}
    for rec in data:
        by_domain.setdefault(rec["domain"], rec)
    for i, rec in enumerate(data):
        labels = rec["domain"].split(".")
        cats = set(rec["category"])
        for k in range(1, len(labels) - 1):
            parent = ".".join(labels[k:])
            p = by_domain.get(parent)
            if p is None or p.get("match", "suffix") != "suffix":
                continue
            overlap = sorted(cats & set(p["category"]))
            if overlap:
                errors.append(
                    f"redundant: record {i}: '{rec['domain']}' is already covered by suffix entry "
                    f"'{parent}' (category: {', '.join(overlap)}); remove it"
                )
                break
    return errors


def validate(path):
    try:
        data = load(path)
    except FileNotFoundError:
        return [f"file not found: {path}"]
    except json.JSONDecodeError as e:
        return [f"invalid JSON: {e}"]
    errors = schema_errors(data)
    if errors:
        return errors
    return date_errors(data) + duplicate_errors(data) + redundant_errors(data)


def main(argv):
    path = Path(argv[1]) if len(argv) > 1 else ROOT / "domains.json"
    errors = validate(path)
    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        print(f"{path}: {len(errors)} error(s)", file=sys.stderr)
        return 1
    count = len(load(path))
    print(f"{path}: OK ({count} domain(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
