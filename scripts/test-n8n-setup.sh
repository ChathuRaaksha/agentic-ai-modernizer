#!/bin/bash

# Test script for n8n environment setup
set -e

echo "Testing n8n Environment Setup"
echo "=============================="
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ .env file not found. Please create it from .env.example"
    exit 1
fi

echo "✅ .env file found"

# Source the .env file
export $(cat .env | grep -v '^#' | xargs)

# Check required environment variables
echo ""
echo "Checking environment variables:"
echo "------------------------------"

required_vars=("LEGACY_REPO_URL" "LEGACY_BRANCH" "WORKDIR" "STACK" "SERVICE_NAME")

for var in "${required_vars[@]}"; do
    if [ -z "${!var}" ]; then
        echo "❌ $var is not set"
        exit 1
    else
        # Hide token in output if present
        if [ "$var" = "LEGACY_REPO_URL" ] && [[ "${!var}" == *"@"* ]]; then
            echo "✅ $var = ${!var/@*@/@[TOKEN]@}"
        else
            echo "✅ $var = ${!var}"
        fi
    fi
done

# Check GitHub token
if [ ! -z "$GITHUB_TOKEN" ]; then
    echo "✅ GITHUB_TOKEN = [SET] (${#GITHUB_TOKEN} characters)"
else
    echo "ℹ️  GITHUB_TOKEN = [NOT SET] (only needed for private repos)"
fi

echo ""
echo "Docker Compose Status:"
echo "---------------------"

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null && ! command -v docker &> /dev/null; then
    echo "❌ Docker or docker-compose not found"
    exit 1
fi

echo "✅ Docker is available"

# Check if n8n container is running
if docker ps | grep -q agentic-modernizer-n8n; then
    echo "✅ n8n container is running"
    echo ""
    echo "n8n should be accessible at: http://localhost:5678"
    echo "Username: ${N8N_BASIC_AUTH_USER:-admin}"
    echo "Password: ${N8N_BASIC_AUTH_PASSWORD:-password}"
else
    echo "⚠️  n8n container is not running"
    echo ""
    echo "To start n8n, run:"
    echo "  docker-compose up -d"
fi

echo ""
echo "Test Repository Access:"
echo "----------------------"

# Ensure we're using HTTPS URL format
REPO_URL="$LEGACY_REPO_URL"

# Check URL format and warn if using SSH
if [[ "$REPO_URL" == git@github.com:* ]]; then
    echo "⚠️  Warning: Using SSH URL format. Converting to HTTPS..."
    # Convert git@github.com:user/repo.git to https://github.com/user/repo.git
    REPO_PATH=${REPO_URL#git@github.com:}
    REPO_URL="https://github.com/${REPO_PATH}"
    echo "   Converted to: $REPO_URL"
fi

# Ensure URL ends with .git
if [[ "$REPO_URL" == "https://github.com/"* ]] && [[ "$REPO_URL" != *.git ]]; then
    REPO_URL="${REPO_URL}.git"
fi

# If GitHub token is provided, inject it for private repos
TEST_URL="$REPO_URL"
if [ ! -z "$GITHUB_TOKEN" ] && [[ "$REPO_URL" == "https://github.com/"* ]] && [[ "$REPO_URL" != *"@"* ]]; then
    REPO_PATH=${REPO_URL#https://github.com/}
    TEST_URL="https://${GITHUB_TOKEN}@github.com/${REPO_PATH}"
    echo "   Using GitHub token for authentication"
fi

# Test if the legacy repo URL is accessible
echo "   Testing access to repository..."
if git ls-remote "$TEST_URL" &> /dev/null; then
    echo "✅ Legacy repository is accessible"
    echo "   URL: ${REPO_URL}"
    echo "   Branch: ${LEGACY_BRANCH}"
else
    echo "❌ Cannot access legacy repository"
    echo "   URL: ${REPO_URL}"
    echo ""
    echo "   Possible reasons:"
    echo "   1. Repository URL is incorrect"
    echo "   2. Repository is private and needs a GitHub token"
    echo "   3. GitHub token is invalid or doesn't have 'repo' scope"
    echo "   4. Network connectivity issues"
    echo ""
    echo "   To fix for private repositories:"
    echo "   1. Create a token at: https://github.com/settings/tokens/new"
    echo "   2. Select 'repo' scope"
    echo "   3. Add to .env: GITHUB_TOKEN=ghp_your_token_here"
fi

echo ""
echo "=============================="
echo "Environment setup test complete!"