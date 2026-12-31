#!/usr/bin/env python3
"""Normalize and sort domains.json in place.

  * domains are lowercased, trimmed, a trailing dot is removed, and
    internationalized names are converted to punycode
  * "match": "suffix" is dropped, since suffix is the default
  * categories are ordered as blocked, sanctioned
  * keys are ordered as domain, category, match, added, note
  * records are sorted by domain
  * output is UTF-8 without BOM, LF line endings, 2-space indent

Usage:
  python scripts/format.py [path/to/domains.json] [--check]

--check exits 1 if the file would change, without writing it.
Run scripts/validate.py afterwards.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATEGORY_ORDER = ["blocked", "sanctioned"]
KEY_ORDER = ["domain", "category", "match", "added", "note"]


def normalize_domain(domain):
    d = domain.strip().lower().rstrip(".")
    try:
        d.encode("ascii")
    except UnicodeEncodeError:
        d = d.encode("idna").decode("ascii")
    return d


def normalize_record(rec):
    out = dict(rec)
    if isinstance(out.get("domain"), str):
        out["domain"] = normalize_domain(out["domain"])
    if isinstance(out.get("category"), list):
        cats = list(dict.fromkeys(out["category"]))
        out["category"] = sorted(cats, key=lambda c: CATEGORY_ORDER.index(c) if c in CATEGORY_ORDER else 99)
    if out.get("match") == "suffix":
        del out["match"]
    ordered = {k: out[k] for k in KEY_ORDER if k in out}
    for k in out:
        if k not in ordered:
            ordered[k] = out[k]
    return ordered


def format_text(data):
    records = [normalize_record(r) if isinstance(r, dict) else r for r in data]
    records.sort(key=lambda r: r.get("domain", "") if isinstance(r, dict) else "")
    return json.dumps(records, indent=2, ensure_ascii=False) + "\n"


def main(argv):
    args = [a for a in argv[1:] if a != "--check"]
    check = "--check" in argv[1:]
    path = Path(args[0]) if args else ROOT / "domains.json"
    raw = path.read_bytes()
    data = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(data, list):
        print(f"{path}: expected a top-level array", file=sys.stderr)
        return 1
    new = format_text(data).encode("utf-8")
    if new == raw:
        print(f"{path}: already formatted")
        return 0
    if check:
        print(f"{path}: not formatted; run python scripts/format.py")
        return 1
    path.write_bytes(new)
    print(f"{path}: formatted")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
