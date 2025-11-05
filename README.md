# Agentic AI Modernizer - n8n Workflow

<div align="center">

![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)
![Docker](https://img.shields.io/badge/docker-required-blue.svg)
![n8n](https://img.shields.io/badge/n8n-workflow-orange.svg)
![AI Powered](https://img.shields.io/badge/AI-powered-green.svg)

An intelligent, automated legacy application modernization pipeline powered by n8n workflow orchestration, Amazon Q Developer, and cutting-edge AI analysis tools.

[Features](#-key-features) • [Quick Start](#-quick-start) • [Architecture](#-architecture) • [Documentation](#-documentation) • [Demo](#-demo-runbook)

</div>

---

## 🎯 Overview

Transform monolithic Java applications into modern, cloud-native microservices automatically. This system combines workflow automation, AI-driven code analysis, and interactive design review to modernize legacy applications with minimal manual intervention.

### What This Tool Does

- **Analyzes** your legacy Java codebase to understand its structure
- **Proposes** microservices boundaries based on package organization and Spring annotations
- **Generates** architecture diagrams, database schemas, and migration plans
- **Creates** Docker containers and Kubernetes manifests for cloud deployment
- **Integrates** Amazon Q Developer for code improvement recommendations
- **Provides** an interactive review UI for architecture refinement

## ✨ Key Features

### 🎯 Intelligent Microservices Detection
- Automatically analyzes Java Spring monoliths to identify logical service boundaries
- Uses package structure, Spring annotations, and dependency analysis
- Supports custom service definitions via YAML configuration

### 🖼️ Interactive Review Interface
- Beautiful web-based UI for architecture and database schema review
- Live Mermaid diagram editing with real-time preview
- Natural language commands for quick modifications
- Iterative refinement until design is approved

### ✏️ Natural Language Editing
- Describe changes in plain English: "rename user-service to account-service"
- AI-powered change request processor
- Direct Mermaid diagram editing also supported

### 📦 Per-Service Artifact Generation
- Individual Dockerfiles for each microservice
- Service-specific Kubernetes manifests (Deployment, Service, Ingress)
- Maintains both microservices and monolithic deployment options

### 🔄 Comprehensive Analysis Pipeline
- Dependency analysis with Maven
- Test coverage comparison (before/after)
- Security vulnerability scanning (SBOM + CVE detection)
- Code quality metrics

### 🤖 AI-Powered Recommendations
- Integration with Amazon Q Developer for code improvements
- Automated PR creation with suggested changes
- Context-aware modernization suggestions

## 🚀 Quick Start

### Prerequisites

- **Docker** and **Docker Compose** (v2.0+)
- **Git**
- An **OpenRouter API key** (free at [openrouter.ai](https://openrouter.ai))

> **Note:** Python3, Maven, and other analysis tools are automatically installed in the Docker container - no need to install them on your host system!

### Installation

1. **Clone this repository**
   ```bash
   git clone https://github.com/ChathuRaaksha/agentic-ai-modernizer.git
   cd agentic-ai-modernizer
   ```

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   cp configs/configuration.ini.example configs/configuration.ini
   ```
   
   Edit `.env` and set your values:
   ```bash
   # Required: Your legacy repository
   LEGACY_REPO_URL=https://github.com/your-org/legacy-app.git
   LEGACY_BRANCH=master
   
   # Required: OpenRouter API for AI analysis
   OPENROUTER_API_KEY=your_api_key_here
   OPENROUTER_MODEL=amazon/nova-micro-v1
   
   # Optional: For private repositories
   GITHUB_TOKEN=ghp_your_token_here
   ```

3. **Get OpenRouter API Key** (Required)
   - Sign up at [OpenRouter](https://openrouter.ai)
   - Get your API key from [OpenRouter Keys](https://openrouter.ai/keys)
   - Add credits to your account ($5 is usually sufficient)
   - Recommended model: `amazon/nova-micro-v1` (cost-effective, good for code)

4. **Start the n8n container**
   ```bash
   docker-compose up -d
   ```

5. **Verify the setup**
   ```bash
   # Test Python3 installation
   docker-compose exec n8n python3 --version
   
   # Test environment variables
   docker-compose exec n8n env | grep -E "(WORKDIR|LEGACY_REPO_URL)"
   
   # View logs
   docker-compose logs -f
   ```

6. **Access n8n**
   - Open `http://localhost:5678` in your browser
   - Login with credentials from `.env` (default: admin/password)

### Running Your First Modernization

1. **Import the workflow**
   - In n8n, create a new workflow
   - Copy the content from `n8n/workflow.json`
   - Paste into the n8n editor (Ctrl/Cmd + V)
   - Save the workflow

2. **Execute the workflow**
   - Click the "Execute Workflow" button
   - The workflow will:
     - Clone your legacy repository
     - Analyze the codebase structure
     - Detect service boundaries
     - Generate architecture diagrams
     - Open interactive review UI

3. **Review and approve**
   - When prompted, open `http://localhost:7654`
   - Review the proposed microservices architecture
   - Make changes using natural language or direct editing
   - Click "Approve" to continue or "Cancel" to refine

4. **Get your artifacts**
   - Generated files will be in `services/<service-name>/`
   - Docker images and K8s manifests ready for deployment
   - Detailed migration plan in `reports/migration_plan.md`

## 🏗️ Architecture

### Workflow Pipeline

```
┌─────────────────────┐
│  Clone Repository   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Analyze Codebase   │
│  - Dependencies     │
│  - Controllers      │
│  - Service Bounds   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Interactive Review  │
│  - Architecture     │
│  - Database Schema  │
│  - Migration Plan   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Generate Artifacts  │
│  - Dockerfiles      │
│  - K8s Manifests    │
│  - Documentation    │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Quality Checks     │
│  - Coverage Delta   │
│  - SBOM Analysis    │
│  - Vulnerability    │
└─────────────────────┘
```

### Technology Stack

- **Orchestration:** n8n (workflow automation)
- **AI Analysis:** OpenRouter API (Amazon Nova, GPT, Claude)
- **Containerization:** Docker
- **Deployment:** Kubernetes
- **Analysis Tools:** Maven, JaCoCo, Python
- **Visualization:** Mermaid diagrams
- **UI Framework:** Flask (interactive review)

## 📚 Documentation

### Environment Variables

#### Required Configuration

| Variable | Description | Example |
|----------|-------------|---------|
| `LEGACY_REPO_URL` | Git repository URL of legacy application | `https://github.com/org/app.git` |
| `LEGACY_BRANCH` | Branch to modernize | `master` or `main` |
| `WORKDIR` | Working directory for modernization | `/data/modernizer` |
| `STACK` | Technology stack | `java` |
| `SERVICE_NAME` | Service name being modernized | `legacy-order-service` |
| `OPENROUTER_API_KEY` | OpenRouter API key for AI analysis | `sk-or-v1-...` |
| `OPENROUTER_MODEL` | AI model to use | `amazon/nova-micro-v1` |

#### GitHub Authentication (Private Repos)

| Variable | Description | How to Get |
|----------|-------------|------------|
| `GITHUB_TOKEN` | Personal Access Token | [Create PAT](https://github.com/settings/tokens/new) with `repo` scope |

#### Microservices Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `PACKAGE_ROOT` | Java package root for analysis | `com.company.legacy` |
| `SERVICES_CONFIG` | Path to service definitions YAML | `configs/services_map.yaml` |
| `SERVICE_NAMES` | JSON array of service names | `[]` (auto-detect) |
| `INTERACTIVE_REVIEW` | Enable interactive review UI | `true` |
| `PREVIEW_HOST` | Preview server host | `127.0.0.1` |
| `PREVIEW_PORT` | Preview server port | `7654` |

### Configuring Service Boundaries

You have three options for defining microservices:

#### Option 1: Automatic Detection (Default)
Let the AI analyze your codebase:
```bash
PACKAGE_ROOT=com.yourcompany.app
```

#### Option 2: Configuration File
Define services explicitly in `configs/services_map.yaml`:
```yaml
services:
  - name: user-service
    packages: [user, auth, profile]
    db: postgres
    events: [user.created, user.updated]
  
  - name: order-service
    packages: [order, cart, checkout]
    db: postgres
    events: [order.placed, order.shipped]
  
  - name: payment-service
    packages: [payment, billing]
    db: postgres
    events: [payment.processed]
```

#### Option 3: Environment Override
Specify service names directly:
```bash
SERVICE_NAMES='["user-service", "order-service", "payment-service"]'
```

### Interactive Review Commands

During the review phase, use these natural language commands:

- **Rename service:** `rename: old-service -> new-service`
- **Add service:** `add_service: payment-service`
- **Connect to database:** `connect: payment-service -> DB`
- **Remove connection:** `remove_edge: service-a -> service-b`
- **Add database table:** `add_table: Orders(id, user_id, total)`
- **Remove table:** `remove_table: TempTable`
- **Manual edit:** Directly edit Mermaid diagrams in the text area

### Disabling Interactive Review

For CI/CD pipelines or automated runs:
```bash
INTERACTIVE_REVIEW=false
```

## 📊 Generated Outputs

The workflow produces comprehensive modernization artifacts organized by service:

```
.
├── services/
│   ├── user-service/
│   │   ├── Dockerfile
│   │   └── k8s/
│   │       ├── deployment.yaml
│   │       ├── service.yaml
│   │       └── ingress.yaml
│   ├── order-service/
│   │   ├── Dockerfile
│   │   └── k8s/
│   └── ...
├── docs/
│   ├── architecture_before.mmd      # Original monolith
│   ├── architecture_after_micro.mmd # Microservices design
│   └── db_after.mmd                 # Database schema
├── reports/
│   ├── boundaries.json              # Service boundaries
│   ├── migration_plan.md           # Detailed migration guide
│   ├── coverage/
│   │   ├── before/                  # Baseline coverage
│   │   └── after/                   # Post-mod coverage
│   ├── sbom.json                    # Software Bill of Materials
│   └── vulnerabilities.json         # Security scan results
└── analysis/
    ├── deps.txt                     # Dependency tree
    ├── controllers.json             # API endpoints
    └── routes.json                  # URL mappings
```

## 🎬 Demo Runbook

A structured 5-7 minute demonstration flow:

### Demo Script

1. **Opening (30s)** - Problem Statement
   - Legacy monoliths are expensive to maintain
   - Manual modernization takes months
   - High risk of breaking existing functionality

2. **Workflow Overview (1m)** - Show the Pipeline
   - Display n8n workflow diagram
   - Explain each phase: Clone → Analyze → Review → Generate
   - Highlight automation benefits

3. **Live Execution (2m)** - Run the Modernization
   - Execute workflow on sample legacy app
   - Show real-time progress through nodes
   - Pause at interactive review phase

4. **Interactive Review (1.5m)** - Architecture Refinement
   - Open preview UI at `localhost:7654`
   - Show Mermaid architecture diagram
   - Demonstrate natural language editing
   - Approve the design to continue

5. **Results (1.5m)** - Generated Artifacts
   - Navigate to `services/` directory structure
   - Show per-service Dockerfiles
   - Display K8s manifests
   - Open migration plan report

6. **Metrics (1m)** - Measurable Improvements
   - Coverage delta comparison
   - Vulnerability reduction report
   - Code quality metrics
   - SBOM analysis

7. **Closing (30s)** - Business Value
   - Reduced modernization time: weeks → hours
   - Lower risk with automated analysis
   - Cloud-ready deployment artifacts
   - Comprehensive audit trail

### Key Talking Points

- **Automation**: Reduces manual effort by 90%
- **AI-Driven**: Context-aware recommendations
- **Iterative**: Review and refine until perfect
- **Production-Ready**: Docker + K8s artifacts included
- **Measurable**: Quantifiable quality improvements

## 🔧 Troubleshooting

### Common Issues

#### 1. Environment Variables Not Found
**Symptoms:** Workflow fails with missing variable errors

**Solutions:**
- Verify `.env` file exists and is properly formatted
- Restart Docker container: `docker-compose restart n8n`
- Check environment with: `docker-compose exec n8n env`

#### 2. Repository Clone Fails
**Symptoms:** Git clone step fails

**Solutions:**
- Verify repository URL is accessible
- For private repos, ensure `GITHUB_TOKEN` is set correctly
- Check network connectivity
- Test clone manually: `git clone <your-repo-url>`

#### 3. OpenRouter API Errors
**Symptoms:** Analysis fails with API errors

**Solutions:**
- Verify API key is valid: check [OpenRouter Keys](https://openrouter.ai/keys)
- Ensure you have credits in your account
- Check rate limits haven't been exceeded
- Try a different model (e.g., `gpt-3.5-turbo`)

#### 4. Interactive Review Not Loading
**Symptoms:** Preview server doesn't open at port 7654

**Solutions:**
- Check if port is already in use: `lsof -i :7654`
- Verify Docker port mapping in `docker-compose.yml`
- Check container logs: `docker-compose logs n8n`
- Try accessing: `http://127.0.0.1:7654` instead of localhost

#### 5. Analysis Scripts Fail
**Symptoms:** Python or Maven scripts fail to execute

**Solutions:**
- Verify scripts are executable: `chmod +x scripts/*.sh`
- Check Python version: `docker-compose exec n8n python3 --version`
- Ensure Maven is present: `docker-compose exec n8n mvn --version`
- Review script logs in n8n execution view

#### 6. Coverage Reports Missing
**Symptoms:** No coverage data generated

**Solutions:**
- Verify JaCoCo plugin in `pom.xml`
- Ensure tests run successfully: `mvn test`
- Check for `target/site/jacoco` directory
- Review test execution logs

#### 7. Docker Build Fails
**Symptoms:** Container creation fails

**Solutions:**
- Ensure Docker daemon is running: `docker info`
- Check disk space: `df -h`
- Verify Dockerfile template syntax
- Try manual build: `docker build -t test .`

### Getting Help

1. **Check Logs**
   ```bash
   # n8n workflow logs
   docker-compose logs -f n8n
   
   # Execution logs in n8n UI
   # Click on failed node → View Details
   ```

2. **Verify Setup**
   ```bash
   # Run test script
   ./scripts/test-n8n-setup.sh
   ```

3. **GitHub Issues**
   - Search existing issues: [GitHub Issues](https://github.com/ChathuRaaksha/agentic-ai-modernizer/issues)
   - Create new issue with:
     - Error message
     - Steps to reproduce
     - Environment details

4. **Debug Mode**
   ```bash
   # Enable verbose logging
   docker-compose exec n8n n8n start --verbose
   ```

## 🔒 Security Considerations

### Secrets Management

- **Never commit `.env` files** - Already in `.gitignore`
- **Rotate API keys regularly** - Especially for production use
- **Use GitHub secrets** - For CI/CD workflows
- **Limit token scopes** - Only grant necessary permissions

### Private Repository Access

When working with private repositories:

1. Create a GitHub Personal Access Token
2. Grant only `repo` scope (minimum required)
3. Store in `.env` file (never commit)
4. Token is automatically injected into git URLs

### Network Security

- n8n runs on localhost by default
- For production, use HTTPS with proper certificates
- Restrict webhook endpoints with authentication
- Use VPNs or private networks for cloud deployments

## 🚢 CI/CD Integration

### GitHub Actions Example

```yaml
name: Modernize Legacy App

on:
  workflow_dispatch:
  push:
    branches: [main]

jobs:
  modernize:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Environment
        run: |
          cp .env.example .env
          echo "LEGACY_REPO_URL=${{ secrets.LEGACY_REPO }}" >> .env
          echo "OPENROUTER_API_KEY=${{ secrets.OPENROUTER_KEY }}" >> .env
          echo "INTERACTIVE_REVIEW=false" >> .env
      
      - name: Run Modernization
        run: |
          docker-compose up -d
          # Trigger workflow via n8n API
          curl -X POST http://localhost:5678/webhook/modernize
      
      - name: Upload Artifacts
        uses: actions/upload-artifact@v3
        with:
          name: modernization-results
          path: |
            services/
            reports/
            docs/
```

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Make your changes** with clear commit messages
4. **Test thoroughly** - ensure workflows still execute
5. **Submit a pull request** with description of changes

### Development Setup

```bash
# Clone your fork
git clone https://github.com/your-username/agentic-ai-modernizer.git

# Create feature branch
git checkout -b feature/my-feature

# Make changes and test
docker-compose up -d
# ... test your changes ...

# Commit and push
git add .
git commit -m "Add amazing feature"
git push origin feature/my-feature
```

## 📝 License

This project is licensed under the **Apache License 2.0** - see the [LICENSE](LICENSE) file for details.

### Apache 2.0 License Summary

- ✅ Commercial use allowed
- ✅ Modification allowed
- ✅ Distribution allowed
- ✅ Patent use allowed
- ✅ Private use allowed
- ⚠️ Must include license and copyright notice
- ⚠️ Changes must be documented

## 🌟 Acknowledgments

- **n8n** - Workflow automation platform
- **Amazon Q Developer** - AI-powered code analysis
- **OpenRouter** - AI model API aggregator
- **Mermaid** - Diagram generation
- **Docker** & **Kubernetes** - Containerization and orchestration

---

<div align="center">

**Built with ❤️ for the legacy modernization community**

[Report Bug](https://github.com/ChathuRaaksha/agentic-ai-modernizer/issues) • [Request Feature](https://github.com/ChathuRaaksha/agentic-ai-modernizer/issues) • [Documentation](https://github.com/ChathuRaaksha/agentic-ai-modernizer/wiki)

</div>
