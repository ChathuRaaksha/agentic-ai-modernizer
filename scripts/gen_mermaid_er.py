#!/usr/bin/env python3
import argparse, re, pathlib

parser = argparse.ArgumentParser()
parser.add_argument('--schema', required=True)
parser.add_argument('--out', required=True)
args = parser.parse_args()

sql = pathlib.Path(args.schema).read_text(errors='ignore')
tables = re.findall(r'CREATE\\s+TABLE\\s+(\\w+)\\s*\\((.*?)\\);', sql, flags=re.S|re.I)
with open(args.out, 'w') as out:
    out.write("```mermaid\n")
    out.write("erDiagram\n")
    for name, body in tables:
        out.write(f"  {name.upper()} {{\n")
        for line in body.splitlines():
            col = line.strip().split()[0] if line.strip() else None
            if col and col.upper() not in ('PRIMARY', 'FOREIGN', 'CONSTRAINT'):
                out.write(f"    string {col}\n")
        out.write("  }\n")
    out.write("```")
