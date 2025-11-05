#!/usr/bin/env python3
import argparse, re, os, pathlib, json

parser = argparse.ArgumentParser()
parser.add_argument('--src', required=True)
parser.add_argument('--out', required=True)
parser.add_argument('--services-json', help='JSON file with services configuration')
args = parser.parse_args()

controllers = []
routes = []

for root, _, files in os.walk(args.src):
    for f in files:
        if f.endswith(".java"):
            p = pathlib.Path(root) / f
            text = p.read_text(errors='ignore')
            if re.search(r'@(RestController|Controller)\b', text):
                controllers.append(p.as_posix())
            for m in re.finditer(r'@(RequestMapping|GetMapping|PostMapping|PutMapping|DeleteMapping|PatchMapping)\s*\(', text):
                routes.append((p.as_posix(), m.group(1)))

# Load services if provided
services = []
if args.services_json and os.path.exists(args.services_json):
    try:
        with open(args.services_json, 'r') as f:
            services = json.load(f)
    except Exception as e:
        print(f"Warning: Could not load services JSON: {e}")

# Generate diagram
with open(args.out, 'w') as out:
    out.write("```mermaid\n")
    out.write("graph LR\n")
    out.write("  Client((Client))\n")
    
    if services:
        # Microservices architecture
        out.write("  Gateway[API Gateway]\n")
        out.write("  Client --> Gateway\n")
        
        for svc in services:
            svc_name = svc.get('name', 'unknown')
            svc_id = svc_name.replace('-', '_')
            out.write(f"  {svc_id}[{svc_name}]\n")
            out.write(f"  Gateway --> {svc_id}\n")
            
            # Add database connections if specified
            if svc.get('db'):
                db_id = f"DB_{svc_id}"
                out.write(f"  {db_id}[(DB: {svc['db']})]\n")
                out.write(f"  {svc_id} --> {db_id}\n")
            
            # Add event connections if specified
            if svc.get('events'):
                out.write(f"  {svc_id} -->|publishes| MQ\n")
        
        out.write("  MQ[(Message Queue)]\n")
        
        # Add service-to-service communications if known
        for svc in services:
            if svc.get('dependencies'):
                svc_id = svc['name'].replace('-', '_')
                for dep in svc['dependencies']:
                    dep_id = dep.replace('-', '_')
                    out.write(f"  {svc_id} --> {dep_id}\n")
    else:
        # Original monolithic architecture
        for idx, c in enumerate(sorted(set(controllers))):
            cn = f"Ctrl{idx}"
            out.write(f"  {cn}[{os.path.basename(c)}]\n")
            out.write(f"  Client --> {cn}\n")
        out.write("  DB[(Database)]\n")
        if controllers:
            out.write(f"  {' '.join([f'Ctrl{i}' for i in range(len(controllers))])} --> DB\n")
        out.write("  MQ[(RabbitMQ)]\n")
    
    if routes:
        out.write("  note[\"Detected routes: " + str(len(routes)) + "\"]\n")
    
    out.write("```")
