#!/usr/bin/env node

// This script fixes the n8n workflow to ensure proper variable substitution
const fs = require('fs');
const path = require('path');

const workflowPath = path.join(__dirname, '..', 'n8n', 'workflow.json');
const workflow = JSON.parse(fs.readFileSync(workflowPath, 'utf8'));

// Fix the SetupEnvironment node to output properly
const setupNode = workflow.nodes.find(n => n.name === 'Setup Environment');
if (setupNode) {
  setupNode.parameters.jsCode = `
// Get environment variables with proper fallbacks
const config = {
  LEGACY_REPO_URL: $env.LEGACY_REPO_URL || 'https://github.com/shibbirmcc/agentic-ai-hackaton-legacy-monolith-service.git',
  LEGACY_BRANCH: $env.LEGACY_BRANCH || 'main',
  WORKDIR: $env.WORKDIR || '/data/modernizer',
  STACK: $env.STACK || 'java',
  SERVICE_NAME: $env.SERVICE_NAME || 'legacy-order',
  SERVICES_CONFIG: $env.SERVICES_CONFIG || 'configs/services_map.yaml',
  SERVICE_NAMES: $env.SERVICE_NAMES || '',
  PACKAGE_ROOT: $env.PACKAGE_ROOT || 'com.company.legacy',
  INTERACTIVE_REVIEW: $env.INTERACTIVE_REVIEW || 'true',
  PREVIEW_HOST: $env.PREVIEW_HOST || '127.0.0.1',
  PREVIEW_PORT: $env.PREVIEW_PORT || '7654',
  WEBHOOK_SECRET: $env.WEBHOOK_SECRET || 'modernizer-secret-key'
};

// Return the configuration
return [config];
`;
}

// Save the fixed workflow
fs.writeFileSync(workflowPath, JSON.stringify(workflow, null, 2));
console.log('Workflow fixed successfully!');