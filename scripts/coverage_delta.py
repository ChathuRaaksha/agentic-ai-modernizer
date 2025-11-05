#!/usr/bin/env python3
import argparse, xml.etree.ElementTree as ET, json

p = argparse.ArgumentParser()
p.add_argument('--before', required=True)
p.add_argument('--after', required=True)
args = p.parse_args()

def pct(path):
    try:
        root = ET.parse(path).getroot()
        c = root.find('.//counter[@type="INSTRUCTION"]')
        if c is None:
            return 0.0
        covered = int(c.attrib['covered']); missed = int(c.attrib['missed'])
        return round(100.0 * covered / (covered + missed + 1e-9), 2)
    except Exception:
        return 0.0

res = {"before": pct(args.before), "after": pct(args.after)}
res["delta"] = round(res["after"] - res["before"], 2)
print(json.dumps(res, indent=2))
