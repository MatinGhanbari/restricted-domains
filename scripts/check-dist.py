#!/usr/bin/env python3
"""Check that a dist directory contains every expected output file.

Usage:
  python scripts/check-dist.py dist [--expect-domains]
"""
import sys
from pathlib import Path

LISTS = ["blocked", "sanctioned", "all"]
PER_LIST = [
    "{n}.txt", "{n}-suffix.txt", "{n}-full.txt",
    "{n}.sing-box.json", "{n}.srs",
    "{n}.clash.yaml", "{n}.mrs",
    "{n}.dnsmasq.conf", "{n}.adguard.txt", "{n}.shadowrocket.list",
    "{n}.geosite.src",
]


def read_varint(b, i):
    shift = 0
    value = 0
    while True:
        c = b[i]
        i += 1
        value |= (c & 0x7F) << shift
        if c < 0x80:
            return value, i
        shift += 7


def geosite_names(data):
    names = []
    i = 0
    while i < len(data):
        tag, i = read_varint(data, i)
        length, i = read_varint(data, i)
        entry = data[i:i + length]
        i += length
        if tag != 0x0A:
            raise ValueError("unexpected field in GeoSiteList")
        j = 0
        while j < len(entry):
            t, j = read_varint(entry, j)
            ln, j = read_varint(entry, j)
            if t == 0x0A:
                names.append(entry[j:j + ln].decode())
            j += ln
    return names


def main(argv):
    dist = Path(argv[1]) if len(argv) > 1 else Path("dist")
    expect_domains = "--expect-domains" in argv
    missing = []
    for n in LISTS:
        for pattern in PER_LIST:
            p = dist / pattern.format(n=n)
            if not p.exists():
                if p.suffix == ".mrs" and (dist / f"{n}.clash.yaml").read_text(encoding="utf-8").strip() == "payload: []":
                    continue
                missing.append(p.name)
            elif p.suffix == ".mrs" and (dist / f"{n}.clash.yaml").read_text(encoding="utf-8").strip() == "payload: []":
                continue
            elif expect_domains and p.stat().st_size == 0:
                missing.append(p.name + " (empty)")
    for extra in ["geosite.dat", "source.sha256"]:
        if not (dist / extra).exists():
            missing.append(extra)
    if missing:
        print("missing or empty: " + ", ".join(missing), file=sys.stderr)
        return 1
    names = geosite_names((dist / "geosite.dat").read_bytes())
    if names != ["IR-BLOCKED", "IR-SANCTIONED", "IR-RESTRICTED"]:
        print(f"unexpected geosite lists: {names}", file=sys.stderr)
        return 1
    for p in sorted(dist.iterdir()):
        print(f"{p.stat().st_size:8d}  {p.name}")
    print("geosite lists: " + ", ".join(names))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
