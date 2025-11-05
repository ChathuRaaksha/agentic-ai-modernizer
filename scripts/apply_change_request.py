#!/usr/bin/env python3
"""
Apply Change Request Script
Processes user change requests to modify Mermaid diagrams and migration plan
"""

import re
import argparse
import logging
from pathlib import Path
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChangeRequestProcessor:
    def __init__(self, arch_file, er_file, plan_file, prompt_file):
        self.arch_file = Path(arch_file)
        self.er_file = Path(er_file)
        self.plan_file = Path(plan_file)
        self.prompt_file = Path(prompt_file)
        self.log_file = Path('reports/change_request.log')
        self.changes = []
        
    def read_file(self, filepath):
        """Read file content"""
        try:
            if filepath.exists():
                return filepath.read_text()
        except Exception as e:
            logger.error(f"Error reading {filepath}: {e}")
        return ""
    
    def write_file(self, filepath, content):
        """Write file content"""
        try:
            filepath.parent.mkdir(parents=True, exist_ok=True)
            filepath.write_text(content)
            return True
        except Exception as e:
            logger.error(f"Error writing {filepath}: {e}")
            return False
    
    def log_change(self, change_type, details):
        """Log changes to file"""
        timestamp = datetime.now().isoformat()
        log_entry = f"[{timestamp}] {change_type}: {details}\n"
        self.changes.append(log_entry)
        
        try:
            self.log_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.log_file, 'a') as f:
                f.write(log_entry)
        except Exception as e:
            logger.error(f"Error logging change: {e}")
    
    def process_service_rename(self, old_name, new_name, content):
        """Rename a service in content"""
        pattern = re.compile(r'\b' + re.escape(old_name) + r'\b')
        new_content = pattern.sub(new_name, content)
        if new_content != content:
            self.log_change('SERVICE_RENAME', f'{old_name} -> {new_name}')
            return new_content
        return content
    
    def add_service_node(self, service_name, arch_content):
        """Add a new service node to architecture diagram"""
        if 'graph' in arch_content or 'flowchart' in arch_content:
            lines = arch_content.split('\n')
            insert_idx = -1
            
            # Find where to insert the new service
            for i, line in enumerate(lines):
                if '-->' in line or '---' in line:
                    insert_idx = i
                    break
            
            if insert_idx > 0:
                new_node = f'    {service_name}[{service_name}]'
                lines.insert(insert_idx, new_node)
                self.log_change('ADD_SERVICE', service_name)
                return '\n'.join(lines)
        
        return arch_content
    
    def connect_services(self, source, target, arch_content):
        """Add connection between services"""
        if 'graph' in arch_content or 'flowchart' in arch_content:
            lines = arch_content.split('\n')
            
            # Find last connection line
            insert_idx = -1
            for i, line in enumerate(lines):
                if '-->' in line:
                    insert_idx = i + 1
            
            if insert_idx > 0:
                if target.upper() in ['DB', 'DATABASE']:
                    new_edge = f'    {source} -->|uses| Database'
                elif target.upper() in ['MQ', 'MESSAGEQUEUE', 'RABBITMQ']:
                    new_edge = f'    {source} -->|publishes| MessageQueue'
                else:
                    new_edge = f'    {source} --> {target}'
                
                lines.insert(insert_idx, new_edge)
                self.log_change('ADD_CONNECTION', f'{source} -> {target}')
                return '\n'.join(lines)
        
        return arch_content
    
    def remove_edge(self, source, target, arch_content):
        """Remove an edge from the diagram"""
        patterns = [
            f'{source}.*-->.*{target}',
            f'{source}.*---.*{target}',
            f'{target}.*-->.*{source}',
            f'{target}.*---.*{source}'
        ]
        
        for pattern in patterns:
            arch_content = re.sub(r'^\s*' + pattern + r'.*$', '', arch_content, flags=re.MULTILINE)
        
        # Clean up empty lines
        arch_content = re.sub(r'\n\s*\n', '\n', arch_content)
        self.log_change('REMOVE_EDGE', f'{source} -> {target}')
        return arch_content
    
    def add_table(self, table_spec, er_content):
        """Add a table to ER diagram"""
        match = re.match(r'(\w+)\((.*?)\)', table_spec)
        if match:
            table_name = match.group(1)
            columns = match.group(2)
            
            if 'erDiagram' in er_content:
                lines = er_content.split('\n')
                
                # Find where to insert the new table
                insert_idx = len(lines) - 1
                for i, line in enumerate(lines):
                    if '}' in line:  # End of a table definition
                        insert_idx = i + 1
                
                # Format table definition
                table_def = [f'    {table_name} {{']
                for col in columns.split(','):
                    col = col.strip()
                    if col:
                        # Simple type inference
                        if 'id' in col.lower():
                            table_def.append(f'        int {col} PK')
                        elif 'name' in col.lower() or 'email' in col.lower():
                            table_def.append(f'        string {col}')
                        elif 'date' in col.lower() or 'time' in col.lower():
                            table_def.append(f'        datetime {col}')
                        else:
                            table_def.append(f'        string {col}')
                table_def.append('    }')
                
                for line in reversed(table_def):
                    lines.insert(insert_idx, line)
                
                self.log_change('ADD_TABLE', table_name)
                return '\n'.join(lines)
        
        return er_content
    
    def remove_table(self, table_name, er_content):
        """Remove a table from ER diagram"""
        # Remove table definition
        pattern = rf'^\s*{table_name}\s*\{{[^}}]*\}}'
        er_content = re.sub(pattern, '', er_content, flags=re.MULTILINE | re.DOTALL)
        
        # Remove relationships involving this table
        er_content = re.sub(rf'^\s*{table_name}.*\|\|.*$', '', er_content, flags=re.MULTILINE)
        er_content = re.sub(rf'^\s*\w+.*\|\|.*{table_name}.*$', '', er_content, flags=re.MULTILINE)
        
        # Clean up empty lines
        er_content = re.sub(r'\n\s*\n', '\n', er_content)
        self.log_change('REMOVE_TABLE', table_name)
        return er_content
    
    def process_prompt(self):
        """Process the change request prompt"""
        if not self.prompt_file.exists():
            logger.error(f"Prompt file {self.prompt_file} not found")
            return False
        
        prompt = self.read_file(self.prompt_file)
        if not prompt:
            logger.warning("Empty prompt file")
            return True
        
        arch_content = self.read_file(self.arch_file)
        er_content = self.read_file(self.er_file)
        plan_content = self.read_file(self.plan_file)
        
        # Process each line of the prompt
        for line in prompt.split('\n'):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Service rename: "rename: old -> new" (supports hyphens)
            if match := re.match(r'rename:\s*([\w-]+)\s*->\s*([\w-]+)', line, re.IGNORECASE):
                old_name, new_name = match.groups()
                arch_content = self.process_service_rename(old_name, new_name, arch_content)
                plan_content = self.process_service_rename(old_name, new_name, plan_content)
                logger.info(f"Renamed service: {old_name} -> {new_name}")
            
            # Add service: "add_service: name" (supports hyphens)
            elif match := re.match(r'add_service:\s*([\w-]+)', line, re.IGNORECASE):
                service_name = match.group(1)
                arch_content = self.add_service_node(service_name, arch_content)
                logger.info(f"Added service: {service_name}")
            
            # Connect services: "connect: service -> target" (supports hyphens)
            elif match := re.match(r'connect:\s*([\w-]+)\s*->\s*([\w-]+)', line, re.IGNORECASE):
                source, target = match.groups()
                arch_content = self.connect_services(source, target, arch_content)
                logger.info(f"Connected: {source} -> {target}")
            
            # Remove edge: "remove_edge: A -> B" (supports hyphens)
            elif match := re.match(r'remove_edge:\s*([\w-]+)\s*->\s*([\w-]+)', line, re.IGNORECASE):
                source, target = match.groups()
                arch_content = self.remove_edge(source, target, arch_content)
                logger.info(f"Removed edge: {source} -> {target}")
            
            # Add table: "add_table: Name(columns...)"
            elif match := re.match(r'add_table:\s*(\w+\([^)]+\))', line, re.IGNORECASE):
                table_spec = match.group(1)
                er_content = self.add_table(table_spec, er_content)
                logger.info(f"Added table: {table_spec}")
            
            # Remove table: "remove_table: Name"
            elif match := re.match(r'remove_table:\s*(\w+)', line, re.IGNORECASE):
                table_name = match.group(1)
                er_content = self.remove_table(table_name, er_content)
                logger.info(f"Removed table: {table_name}")
            
            else:
                logger.warning(f"Unrecognized command: {line}")
        
        # Write updated files
        success = True
        if not self.write_file(self.arch_file, arch_content):
            success = False
        if not self.write_file(self.er_file, er_content):
            success = False
        if not self.write_file(self.plan_file, plan_content):
            success = False
        
        # Log summary
        if self.changes:
            logger.info(f"Applied {len(self.changes)} changes")
            for change in self.changes:
                logger.info(f"  - {change.strip()}")
        
        return success

def main():
    parser = argparse.ArgumentParser(description='Apply change requests to architecture diagrams')
    parser.add_argument('--arch', required=True, help='Architecture Mermaid file')
    parser.add_argument('--er', required=True, help='ER Mermaid file')
    parser.add_argument('--plan', required=True, help='Migration plan file')
    parser.add_argument('--prompt-file', required=True, help='File containing change requests')
    
    args = parser.parse_args()
    
    processor = ChangeRequestProcessor(
        args.arch,
        args.er,
        args.plan,
        args.prompt_file
    )
    
    if processor.process_prompt():
        logger.info("Change request processing completed successfully")
        return 0
    else:
        logger.error("Change request processing failed")
        return 1

if __name__ == '__main__':
    exit(main())