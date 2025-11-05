#!/usr/bin/env python3
"""
Interactive Preview Server for Modernizer
Displays Mermaid diagrams and migration plan for review
"""

import os
import json
import logging
import argparse
from pathlib import Path
from flask import Flask, render_template_string, request, jsonify
import requests

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

CONFIG = {
    'host': '127.0.0.1',
    'port': 7654,
    'webhook_url': None,
    'webhook_secret': None,
    'arch_file': 'docs/architecture_after_micro.mmd',
    'er_file': 'docs/db_after.mmd',
    'plan_file': 'reports/migration_plan.md',
    'services_file': 'reports/services_selected.json'
}

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Modernizer Review - Architecture & Migration Plan</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/marked@4/marked.min.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        .header h1 {
            font-size: 2rem;
            margin-bottom: 10px;
        }
        .header p {
            opacity: 0.9;
            font-size: 1.1rem;
        }
        .content {
            padding: 30px;
        }
        .section {
            margin-bottom: 40px;
        }
        .section h2 {
            color: #333;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }
        .diagram-container {
            background: #f8f9fa;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
            overflow-x: auto;
        }
        .mermaid {
            text-align: center;
        }
        .markdown-content {
            background: #f8f9fa;
            border-radius: 8px;
            padding: 20px;
            line-height: 1.6;
        }
        .edit-container {
            display: none;
            margin-top: 20px;
        }
        .edit-container textarea {
            width: 100%;
            min-height: 300px;
            padding: 15px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-family: 'Monaco', 'Menlo', monospace;
            font-size: 14px;
            resize: vertical;
        }
        .edit-container textarea:focus {
            outline: none;
            border-color: #667eea;
        }
        .tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            border-bottom: 2px solid #e1e4e8;
        }
        .tab {
            padding: 10px 20px;
            background: none;
            border: none;
            cursor: pointer;
            font-size: 16px;
            color: #666;
            transition: all 0.3s;
        }
        .tab.active {
            color: #667eea;
            border-bottom: 3px solid #667eea;
            margin-bottom: -2px;
        }
        .tab:hover {
            color: #667eea;
        }
        .tab-content {
            display: none;
        }
        .tab-content.active {
            display: block;
        }
        .action-buttons {
            display: flex;
            gap: 20px;
            justify-content: center;
            margin-top: 40px;
            padding-top: 30px;
            border-top: 2px solid #e1e4e8;
        }
        .btn {
            padding: 15px 40px;
            border: none;
            border-radius: 8px;
            font-size: 18px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .btn-approve {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        .btn-approve:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4);
        }
        .btn-cancel {
            background: #ff6b6b;
            color: white;
        }
        .btn-cancel:hover {
            background: #ff5252;
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(255, 107, 107, 0.4);
        }
        .btn-submit {
            background: #51cf66;
            color: white;
            margin-top: 20px;
        }
        .btn-submit:hover {
            background: #37b24d;
            transform: translateY(-2px);
        }
        .spinner {
            display: none;
            text-align: center;
            padding: 20px;
        }
        .spinner.active {
            display: block;
        }
        .message {
            padding: 15px 20px;
            border-radius: 8px;
            margin-top: 20px;
            display: none;
        }
        .message.success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
            display: block;
        }
        .message.error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
            display: block;
        }
        .services-list {
            background: #f8f9fa;
            border-radius: 8px;
            padding: 20px;
        }
        .service-item {
            padding: 10px;
            margin-bottom: 10px;
            background: white;
            border-radius: 6px;
            border-left: 4px solid #667eea;
        }
        .service-name {
            font-weight: 600;
            color: #333;
            margin-bottom: 5px;
        }
        .service-details {
            font-size: 14px;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 Modernizer Architecture Review</h1>
            <p>Review proposed microservices architecture and migration plan</p>
        </div>
        
        <div class="content">
            <div class="section">
                <h2>📊 Proposed Microservices Architecture</h2>
                <div class="diagram-container">
                    <div class="mermaid" id="arch-diagram">{{ arch_mermaid }}</div>
                </div>
            </div>

            <div class="section">
                <h2>🗄️ Database Entity Relationships</h2>
                <div class="diagram-container">
                    <div class="mermaid" id="er-diagram">{{ er_mermaid }}</div>
                </div>
            </div>

            <div class="section">
                <h2>📋 Selected Services</h2>
                <div class="services-list" id="services-list"></div>
            </div>

            <div class="section">
                <h2>📝 Migration Plan</h2>
                <div class="markdown-content" id="migration-plan"></div>
            </div>

            <div class="edit-container" id="edit-container">
                <h2>✏️ Edit Design</h2>
                <div class="tabs">
                    <button class="tab active" onclick="switchTab('direct')">Direct Edit</button>
                    <button class="tab" onclick="switchTab('prompt')">Change Request</button>
                </div>
                
                <div class="tab-content active" id="tab-direct">
                    <h3>Architecture Diagram (Mermaid)</h3>
                    <textarea id="arch-edit" placeholder="Edit Mermaid architecture diagram...">{{ arch_mermaid }}</textarea>
                    
                    <h3 style="margin-top: 20px;">ER Diagram (Mermaid)</h3>
                    <textarea id="er-edit" placeholder="Edit Mermaid ER diagram...">{{ er_mermaid }}</textarea>
                    
                    <h3 style="margin-top: 20px;">Migration Plan (Markdown)</h3>
                    <textarea id="plan-edit" placeholder="Edit migration plan...">{{ plan_markdown }}</textarea>
                </div>
                
                <div class="tab-content" id="tab-prompt">
                    <h3>Describe Changes</h3>
                    <textarea id="change-prompt" placeholder="Describe the changes you want to make...
Examples:
- rename: old-service -> new-service
- add_service: payment-service
- connect: user-service -> DB
- remove_edge: service-a -> service-b
- add_table: Orders(id, user_id, total)"></textarea>
                </div>
                
                <button class="btn btn-submit" onclick="submitChanges()">Submit Changes</button>
            </div>

            <div class="message" id="message"></div>
            <div class="spinner" id="spinner">Processing...</div>

            <div class="action-buttons">
                <button class="btn btn-approve" onclick="approve()">✅ Approve</button>
                <button class="btn btn-cancel" onclick="cancel()">❌ Cancel & Edit</button>
            </div>
        </div>
    </div>

    <script>
        let currentTab = 'direct';
        let servicesData = [];

        mermaid.initialize({ startOnLoad: true });

        window.onload = function() {
            const planMarkdown = `{{ plan_markdown }}`;
            document.getElementById('migration-plan').innerHTML = marked.parse(planMarkdown);
            
            fetch('/state')
                .then(res => res.json())
                .then(data => {
                    if (data.services) {
                        servicesData = data.services;
                        renderServices(data.services);
                    }
                });
        };

        function renderServices(services) {
            const container = document.getElementById('services-list');
            if (!services || services.length === 0) {
                container.innerHTML = '<p>No services data available</p>';
                return;
            }
            
            container.innerHTML = services.map(svc => `
                <div class="service-item">
                    <div class="service-name">${svc.name}</div>
                    <div class="service-details">
                        ${svc.packages ? `Packages: ${svc.packages.join(', ')}` : ''}
                        ${svc.db ? `<br>Database: ${svc.db}` : ''}
                        ${svc.events ? `<br>Events: ${svc.events.join(', ')}` : ''}
                    </div>
                </div>
            `).join('');
        }

        function switchTab(tab) {
            currentTab = tab;
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            
            event.target.classList.add('active');
            document.getElementById('tab-' + tab).classList.add('active');
        }

        function showMessage(text, type) {
            const msg = document.getElementById('message');
            msg.textContent = text;
            msg.className = 'message ' + type;
            setTimeout(() => msg.className = 'message', 5000);
        }

        function approve() {
            const spinner = document.getElementById('spinner');
            spinner.classList.add('active');
            
            fetch('/submit', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ decision: 'approve' })
            })
            .then(res => res.json())
            .then(data => {
                spinner.classList.remove('active');
                if (data.success) {
                    showMessage('✅ Design approved! Proceeding with generation...', 'success');
                    setTimeout(() => window.close(), 2000);
                } else {
                    showMessage('Error: ' + (data.error || 'Unknown error'), 'error');
                }
            })
            .catch(err => {
                spinner.classList.remove('active');
                showMessage('Error: ' + err.message, 'error');
            });
        }

        function cancel() {
            const editContainer = document.getElementById('edit-container');
            editContainer.style.display = editContainer.style.display === 'block' ? 'none' : 'block';
            
            if (editContainer.style.display === 'block') {
                document.querySelector('.btn-cancel').textContent = '↑ Hide Edit Panel';
            } else {
                document.querySelector('.btn-cancel').textContent = '❌ Cancel & Edit';
            }
        }

        function submitChanges() {
            const spinner = document.getElementById('spinner');
            spinner.classList.add('active');
            
            let payload = { decision: 'cancel' };
            
            if (currentTab === 'direct') {
                payload.arch_mmd = document.getElementById('arch-edit').value;
                payload.er_mmd = document.getElementById('er-edit').value;
                payload.plan_md = document.getElementById('plan-edit').value;
            } else {
                payload.change_prompt = document.getElementById('change-prompt').value;
            }
            
            fetch('/submit', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            })
            .then(res => res.json())
            .then(data => {
                spinner.classList.remove('active');
                if (data.success) {
                    showMessage('✅ Changes submitted! Regenerating...', 'success');
                    setTimeout(() => location.reload(), 2000);
                } else {
                    showMessage('Error: ' + (data.error || 'Unknown error'), 'error');
                }
            })
            .catch(err => {
                spinner.classList.remove('active');
                showMessage('Error: ' + err.message, 'error');
            });
        }
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    arch_mermaid = read_file(CONFIG['arch_file'])
    er_mermaid = read_file(CONFIG['er_file'])
    plan_markdown = read_file(CONFIG['plan_file'])
    
    return render_template_string(HTML_TEMPLATE,
        arch_mermaid=arch_mermaid,
        er_mermaid=er_mermaid,
        plan_markdown=plan_markdown
    )

@app.route('/state')
def state():
    """Return current state of files and services"""
    services = []
    if os.path.exists(CONFIG['services_file']):
        try:
            with open(CONFIG['services_file'], 'r') as f:
                services = json.load(f)
        except Exception as e:
            logger.error(f"Error reading services file: {e}")
    
    return jsonify({
        'arch': read_file(CONFIG['arch_file']),
        'er': read_file(CONFIG['er_file']),
        'plan': read_file(CONFIG['plan_file']),
        'services': services
    })

@app.route('/submit', methods=['POST'])
def submit():
    """Forward decision to n8n webhook"""
    try:
        data = request.json
        
        if not CONFIG['webhook_url']:
            return jsonify({'success': False, 'error': 'Webhook URL not configured'})
        
        headers = {
            'Content-Type': 'application/json',
            'X-Modernizer-Secret': CONFIG['webhook_secret'] or ''
        }
        
        # Write files if direct edit
        if data.get('decision') == 'cancel':
            if 'arch_mmd' in data:
                write_file(CONFIG['arch_file'], data['arch_mmd'])
            if 'er_mmd' in data:
                write_file(CONFIG['er_file'], data['er_mmd'])
            if 'plan_md' in data:
                write_file(CONFIG['plan_file'], data['plan_md'])
            if 'change_prompt' in data:
                write_file('reports/change_request.txt', data['change_prompt'])
        
        # Forward to n8n webhook
        response = requests.post(CONFIG['webhook_url'], json=data, headers=headers, timeout=10)
        
        if response.status_code == 200:
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'error': f'Webhook returned {response.status_code}'})
            
    except Exception as e:
        logger.error(f"Error submitting to webhook: {e}")
        return jsonify({'success': False, 'error': str(e)})

def read_file(filepath):
    """Read file content safely"""
    try:
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                return f.read()
    except Exception as e:
        logger.error(f"Error reading {filepath}: {e}")
    return ""

def write_file(filepath, content):
    """Write file content safely"""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w') as f:
            f.write(content)
        return True
    except Exception as e:
        logger.error(f"Error writing {filepath}: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description='Interactive Preview Server')
    parser.add_argument('--host', default='127.0.0.1', help='Host to bind to')
    parser.add_argument('--port', type=int, default=7654, help='Port to listen on')
    parser.add_argument('--webhook-url', required=True, help='n8n webhook URL')
    parser.add_argument('--webhook-secret', help='Webhook secret for authentication')
    parser.add_argument('--arch-file', default='docs/architecture_after_micro.mmd', help='Architecture Mermaid file')
    parser.add_argument('--er-file', default='docs/db_after.mmd', help='ER Mermaid file')
    parser.add_argument('--plan-file', default='reports/migration_plan.md', help='Migration plan file')
    parser.add_argument('--services-file', default='reports/services_selected.json', help='Services JSON file')
    
    args = parser.parse_args()
    
    CONFIG.update({
        'host': args.host,
        'port': args.port,
        'webhook_url': args.webhook_url,
        'webhook_secret': args.webhook_secret,
        'arch_file': args.arch_file,
        'er_file': args.er_file,
        'plan_file': args.plan_file,
        'services_file': args.services_file
    })
    
    logger.info(f"Starting preview server on http://{CONFIG['host']}:{CONFIG['port']}")
    logger.info(f"Webhook URL: {CONFIG['webhook_url']}")
    
    app.run(host=CONFIG['host'], port=CONFIG['port'], debug=False)

if __name__ == '__main__':
    main()