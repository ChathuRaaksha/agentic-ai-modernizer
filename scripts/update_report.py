#!/usr/bin/env python3
"""
Update modernization report with services table
"""

import json
import os
from pathlib import Path

def main():
    workdir = os.environ.get('WORKDIR', '/data/modernizer')
    
    # Read services from file
    services_path = Path(workdir).parent / 'reports' / 'services_selected.json'
    services = []
    
    if services_path.exists():
        try:
            with open(services_path) as f:
                services = json.load(f)
        except:
            pass
    
    # Generate services table
    table_lines = [
        "| Service | Packages | Database | Events |",
        "|---------|----------|----------|--------|"
    ]
    
    for svc in services:
        name = svc.get('name', 'Unknown')
        packages = ', '.join(svc.get('packages', []))
        db = svc.get('db', 'N/A')
        events = ', '.join(svc.get('events', []))
        table_lines.append(f"| {name} | {packages} | {db} | {events} |")
    
    services_table = '\n'.join(table_lines)
    
    # Update report file
    report_path = Path(workdir).parent / 'reports' / 'modernization_report.md'
    
    if report_path.exists():
        try:
            report_content = report_path.read_text()
            updated_content = report_content.replace('{{SERVICES_TABLE}}', services_table)
            report_path.write_text(updated_content)
            print(f"Updated report with {len(services)} services")
        except Exception as e:
            print(f"Error updating report: {e}")
    else:
        print("Report file not found, skipping update")
    
    print("Report update completed")

if __name__ == '__main__':
    main()