#!/bin/bash

echo "======================================"
echo "n8n Container Environment Check"
echo "======================================"

# Check if container is running
if ! docker ps | grep -q "agentic-modernizer-n8n"; then
    echo "❌ Container 'agentic-modernizer-n8n' is not running"
    echo "Start it with: docker-compose up -d"
    exit 1
fi

echo "✅ Container is running"
echo ""

echo "Checking environment variables in container..."
echo "--------------------------------------"

# Check key environment variables
echo "LEGACY variables:"
docker exec agentic-modernizer-n8n sh -c 'env | grep LEGACY || echo "  No LEGACY variables found"'

echo ""
echo "GITHUB variables:"
docker exec agentic-modernizer-n8n sh -c 'env | grep GITHUB || echo "  No GITHUB variables found"'

echo ""
echo "WORKDIR variable:"
docker exec agentic-modernizer-n8n sh -c 'echo "  WORKDIR=$WORKDIR"'

echo ""
echo "N8N variables:"
docker exec agentic-modernizer-n8n sh -c 'env | grep N8N | head -5'

echo ""
echo "======================================"
echo "Testing Git Access"
echo "======================================"

# Test git command
echo "Git version:"
docker exec agentic-modernizer-n8n git --version || echo "❌ Git not installed"

echo ""
echo "Testing network connectivity to GitHub:"
docker exec agentic-modernizer-n8n sh -c 'ping -c 1 github.com > /dev/null 2>&1 && echo "✅ Can reach GitHub" || echo "❌ Cannot reach GitHub"'

echo ""
echo "Testing clone with public repo:"
docker exec agentic-modernizer-n8n sh -c '
    rm -rf /tmp/test-clone
    git clone --depth=1 https://github.com/n8n-io/n8n.git /tmp/test-clone > /dev/null 2>&1
    if [ -d /tmp/test-clone ]; then
        echo "✅ Git clone works"
        rm -rf /tmp/test-clone
    else
        echo "❌ Git clone failed"
    fi
'

echo ""
echo "======================================"
echo "File System Check"
echo "======================================"

echo "Checking /data directory:"
docker exec agentic-modernizer-n8n ls -la /data/ | head -10

echo ""
echo "Checking write permissions:"
docker exec agentic-modernizer-n8n sh -c 'touch /tmp/test-write 2>/dev/null && echo "✅ Can write to /tmp" && rm /tmp/test-write || echo "❌ Cannot write to /tmp"'
docker exec agentic-modernizer-n8n sh -c 'mkdir -p /data/modernizer 2>/dev/null && echo "✅ Can create /data/modernizer" || echo "❌ Cannot create /data/modernizer"'

echo ""
echo "======================================"
echo "Recommendations"
echo "======================================"

# Check if env file exists
if [ -f .env ]; then
    echo "✅ .env file exists"
    echo ""
    echo "Make sure your docker-compose.yml includes:"
    echo "  env_file: .env"
else
    echo "⚠️  No .env file found in current directory"
    echo "Create one with: cp .env.example .env"
fi

echo ""
echo "If variables are missing in container, try:"
echo "1. docker-compose down"
echo "2. docker-compose up -d"
echo "3. Re-import the workflow in n8n"