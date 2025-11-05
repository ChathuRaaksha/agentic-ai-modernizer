#!/bin/bash

# Script to validate GitHub access with or without PAT

echo "=================================================="
echo "GitHub Repository Access Validation"
echo "=================================================="

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
    echo "✓ Loaded .env file"
else
    echo "⚠ No .env file found, using environment variables"
fi

# Check if repository URL is set
if [ -z "$LEGACY_REPO_URL" ]; then
    echo "✗ LEGACY_REPO_URL is not set"
    exit 1
fi

echo ""
echo "Repository URL: $LEGACY_REPO_URL"
echo "Branch: ${LEGACY_BRANCH:-master}"
echo ""

# Construct URL with token if provided
CLONE_URL="$LEGACY_REPO_URL"
if [ ! -z "$GITHUB_TOKEN" ]; then
    echo "✓ GitHub token detected (${#GITHUB_TOKEN} characters)"
    
    # Inject token into URL if not already present
    if [[ ! "$CLONE_URL" == *"@"* ]]; then
        if [[ "$CLONE_URL" == "https://github.com/"* ]]; then
            REPO_PATH="${CLONE_URL#https://github.com/}"
            CLONE_URL="https://${GITHUB_TOKEN}@github.com/${REPO_PATH}"
            echo "✓ Token injected into URL"
        fi
    fi
else
    echo "ℹ No GitHub token provided (assuming public repository)"
fi

# Test repository access
echo ""
echo "Testing repository access..."
echo "--------------------------------------------------"

# Try to list remote refs (doesn't require cloning)
if git ls-remote "$CLONE_URL" > /dev/null 2>&1; then
    echo "✅ SUCCESS: Repository is accessible!"
    echo ""
    echo "Available branches:"
    git ls-remote --heads "$CLONE_URL" | awk '{print "  - " $2}' | sed 's|refs/heads/||'
else
    echo "❌ FAILED: Cannot access repository"
    echo ""
    echo "Possible reasons:"
    echo "1. Repository URL is incorrect"
    echo "2. Repository is private and needs a GitHub token"
    echo "3. GitHub token is invalid or expired"
    echo "4. Network connectivity issues"
    echo ""
    echo "To fix for private repositories:"
    echo "1. Create a PAT at: https://github.com/settings/tokens/new"
    echo "2. Select 'repo' scope"
    echo "3. Add to .env: GITHUB_TOKEN=ghp_your_token_here"
    exit 1
fi

echo ""
echo "=================================================="
echo "Validation Complete"
echo "=================================================="