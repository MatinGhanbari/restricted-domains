#!/usr/bin/env python3
"""Build client rule files from domains.json into dist/.

For each list (blocked, sanctioned, all) this writes the text-based formats.
Binary formats are produced afterwards from these files:
  geosite.dat   go run ./tools/geosite -in dist -out dist/geosite.dat
  <list>.srs    sing-box rule-set compile --output dist/<list>.srs dist/<list>.sing-box.json
  <list>.mrs    mihomo convert-ruleset domain yaml dist/<list>.clash.yaml dist/<list>.mrs

Usage:
  python scripts/build.py [--input domains.json] [--out dist]
"""
import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LISTS = ["blocked", "sanctioned", "all"]
GEOSITE_NAMES = {"blocked": "IR-BLOCKED", "sanctioned": "IR-SANCTIONED", "all": "IR-RESTRICTED"}
DNS_PLACEHOLDER = "DNS_IP"
ADGUARD_PLACEHOLDER = "UPSTREAM"


def match_of(rec):
    return rec.get("match", "suffix")


def select(records, name):
    if name == "all":
        chosen = list(records)
    else:
        chosen = [r for r in records if name in r["category"]]
    return sorted(chosen, key=lambda r: r["domain"])


def lines(items):
    return "".join(item + "\n" for item in items)


def write(path, text):
    path.write_bytes(text.encode("utf-8"))


def build_list(out, name, records):
    domains = [r["domain"] for r in records]
    suffix = [r["domain"] for r in records if match_of(r) == "suffix"]
    full = [r["domain"] for r in records if match_of(r) == "full"]

    write(out / f"{name}.txt", lines(domains))
    write(out / f"{name}-suffix.txt", lines(suffix))
    write(out / f"{name}-full.txt", lines(full))

    rule = {}
    if suffix:
        rule["domain_suffix"] = suffix
    if full:
        rule["domain"] = full
    singbox = {"version": 2, "rules": [rule] if rule else []}
    write(out / f"{name}.sing-box.json", json.dumps(singbox, indent=2) + "\n")

    clash = ["payload:"]
    for r in records:
        prefix = "+." if match_of(r) == "suffix" else ""
        clash.append(f"  - '{prefix}{r['domain']}'")
    write(out / f"{name}.clash.yaml", lines(clash) if records else "payload: []\n")

    write(out / f"{name}.dnsmasq.conf", lines(f"server=/{d}/{DNS_PLACEHOLDER}" for d in domains))
    write(out / f"{name}.adguard.txt", lines(f"[/{d}/]{ADGUARD_PLACEHOLDER}" for d in domains))

    sr = []
    for r in records:
        kind = "DOMAIN-SUFFIX" if match_of(r) == "suffix" else "DOMAIN"
        sr.append(f"{kind},{r['domain']}")
    write(out / f"{name}.shadowrocket.list", lines(sr))

    # Source files for the geosite builder: "<suffix|full>:<domain>" per line.
    write(out / f"{name}.geosite.src", lines(
        f"{'full' if match_of(r) == 'full' else 'suffix'}:{r['domain']}" for r in records))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", default=str(ROOT / "domains.json"))
    parser.add_argument("--out", default=str(ROOT / "dist"))
    args = parser.parse_args(argv)

    src = Path(args.input)
    records = json.loads(src.read_text(encoding="utf-8-sig"))
    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    summary = []
    for name in LISTS:
        chosen = select(records, name)
        build_list(out, name, chosen)
        summary.append(f"{name}={len(chosen)}")

    digest = hashlib.sha256(src.read_bytes()).hexdigest()
    write(out / "source.sha256", digest + "\n")
    print(f"built {out}: " + ", ".join(summary) + f", sha256={digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
