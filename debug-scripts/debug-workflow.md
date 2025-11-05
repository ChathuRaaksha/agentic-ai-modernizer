# Debugging n8n Clone Node Failure

## Step 1: Check What Variables Are Being Passed

In n8n, click on the **Setup Environment** node after it runs and check the **Output** tab. You should see a JSON object with all your environment variables. Make sure they contain actual values, not placeholders.

Expected output:
```json
{
  "LEGACY_REPO_URL": "https://github.com/shibbirmcc/...",
  "LEGACY_BRANCH": "master",
  "WORKDIR": "/data/modernizer",
  ...
}
```

If you see empty values or undefined, the environment variables aren't being loaded.

## Step 2: Test Clone Command Manually

1. Enter the n8n container:
```bash
docker exec -it agentic-modernizer-n8n /bin/sh
```

2. Check if environment variables are loaded:
```bash
env | grep LEGACY
env | grep GITHUB
```

3. Try the clone command manually:
```bash
# First, check what values are available
echo "WORKDIR: $WORKDIR"
echo "LEGACY_REPO_URL: $LEGACY_REPO_URL"
echo "LEGACY_BRANCH: $LEGACY_BRANCH"

# Try to create directory and clone
rm -rf /data/modernizer/test
mkdir -p /data/modernizer/test
cd /data/modernizer/test
git clone --depth=1 --branch master https://github.com/shibbirmcc/agentic-ai-hackaton-legacy-monolith-service.git legacy
```

## Step 3: Check Docker Compose Environment Loading

Make sure your docker-compose.yml has the env_file directive:
```yaml
services:
  n8n:
    env_file: .env
    # or
    environment:
      - LEGACY_REPO_URL=${LEGACY_REPO_URL}
      - LEGACY_BRANCH=${LEGACY_BRANCH}
      - WORKDIR=${WORKDIR}
```

## Step 4: Verify .env File Format

Your .env file should NOT have:
- Spaces around `=`
- Quotes (unless part of the value)
- Export statements

Correct format:
```bash
LEGACY_REPO_URL=https://github.com/shibbirmcc/agentic-ai-hackaton-legacy-monolith-service.git
LEGACY_BRANCH=master
WORKDIR=/data/modernizer
GITHUB_TOKEN=ghp_xxxxx
```

## Step 5: Add Debug Node

Add a new Function node before Clone Repository to debug:

```javascript
console.log('Environment variables:');
console.log('LEGACY_REPO_URL:', $env.LEGACY_REPO_URL);
console.log('LEGACY_BRANCH:', $env.LEGACY_BRANCH);
console.log('WORKDIR:', $env.WORKDIR);

console.log('\nPrevious node data:');
console.log(JSON.stringify($input.all(), null, 2));

return $input.all();
```

## Step 6: Check n8n Environment Variable Access

n8n might need environment variables to be explicitly allowed. Check if you need to set:
```yaml
environment:
  - N8N_ALLOW_ENV_ACCESS=true
```

## Step 7: Use Set Node Instead

If environment variables aren't working, try using a Set node instead of Function node:

1. Delete the Function node
2. Add a **Set** node
3. Manually set values:
   - LEGACY_REPO_URL = `https://github.com/shibbirmcc/agentic-ai-hackaton-legacy-monolith-service.git`
   - LEGACY_BRANCH = `master`
   - WORKDIR = `/data/modernizer`

## Common Issues and Fixes

| Issue | Fix |
|-------|-----|
| `{{$json.WORKDIR}}` in error | Variables not being substituted - check node connections |
| `fatal: repository '' does not exist` | LEGACY_REPO_URL is empty - env vars not loaded |
| `Permission denied` | WORKDIR permissions issue - use `/tmp/modernizer` instead |
| `Network unreachable` | Container can't reach GitHub - check Docker network |
| `Authentication failed` | Private repo needs token - add GITHUB_TOKEN |