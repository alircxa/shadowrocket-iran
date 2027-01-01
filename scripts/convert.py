#!/usr/bin/env python3
"""Convert Chocolate4U Iran-clash-rules lists to Shadowrocket RULE-SET format.

Source format (Clash text):
  +.bale.ai            -> DOMAIN-SUFFIX,bale.ai
  2.144.0.0/14         -> IP-CIDR,2.144.0.0/14
  2001:db8::/32        -> IP-CIDR6,2001:db8::/32

Runs daily in GitHub Actions; output lands in lists/.
Fails loudly (non-zero exit, nothing written) if a source list
comes back empty or suspiciously small, so a bad upstream day
never overwrites good lists.
"""

import ipaddress
import re
import sys
import urllib.request
from pathlib import Path

BASE = "https://raw.githubusercontent.com/Chocolate4U/Iran-clash-rules/release"
OUT_DIR = Path(__file__).resolve().parent.parent / "lists"

# source file -> (output file, kind, minimum sane line count)
LISTS = {
    "ir.txt": ("ir.list", "domain", 10000),
    "category-ads-all.txt": ("ads.list", "domain", 100),
    "malware.txt": ("malware.list", "domain", 100),
    "phishing.txt": ("phishing.list", "domain", 100),
    "cryptominers.txt": ("cryptominers.list", "domain", 10),
    "ircidr.txt": ("ir-ip.list", "ip", 1000),
}

DOMAIN_RE = re.compile(r"^(?=.{1,253}$)([a-z0-9-]+\.)+[a-z]{2,}$")


def fetch(name: str) -> list[str]:
    req = urllib.request.Request(f"{BASE}/{name}", headers={"User-Agent": "shadowrocket-iran-converter"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8", "replace").splitlines()


def convert_domain(lines: list[str]) -> list[str]:
    out = set()
    for raw in lines:
        line = raw.strip().lower()
        if not line or line.startswith("#"):
            continue
        if line.startswith("+."):
            line = line[2:]
        elif line.startswith("."):
            line = line[1:]
        if DOMAIN_RE.match(line):
            out.add(f"DOMAIN-SUFFIX,{line}")
    return sorted(out)


def convert_ip(lines: list[str]) -> list[str]:
    out = set()
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        try:
            net = ipaddress.ip_network(line, strict=False)
        except ValueError:
            continue
        kind = "IP-CIDR6" if net.version == 6 else "IP-CIDR"
        out.add(f"{kind},{net}")
    return sorted(out)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    converted: dict[str, list[str]] = {}

    # Convert everything first; write nothing until all lists pass.
    for src, (dst, kind, minimum) in LISTS.items():
        lines = fetch(src)
        rules = convert_domain(lines) if kind == "domain" else convert_ip(lines)
        if len(rules) < minimum:
            print(f"ABORT: {src} produced only {len(rules)} rules (minimum {minimum})", file=sys.stderr)
            return 1
        converted[dst] = rules
        print(f"{src} -> lists/{dst}: {len(rules)} rules")

    for dst, rules in converted.items():
        (OUT_DIR / dst).write_text("\n".join(rules) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
