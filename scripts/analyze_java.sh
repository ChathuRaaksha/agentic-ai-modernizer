#!/usr/bin/env bash
set -euo pipefail

# Dependencies: mvn, ripgrep (rg)
echo "[*] Analyzing dependencies (Maven jdeps/dependency:tree)..."
mvn -q dependency:tree -DoutputType=text -DoutputFile=deps.txt || true

echo "[*] Extracting endpoints..."
mkdir -p analysis
rg -n --no-heading "@(RestController|Controller)" -g "src/main/java/**/*.java" > analysis/controllers.txt || true
rg -n --no-heading "@(RequestMapping|GetMapping|PostMapping|PutMapping|DeleteMapping|PatchMapping)\\(" -g "src/main/java/**/*.java" > analysis/routes.txt || true

echo "[*] Extracting DB usage..."
rg -n --no-heading "Entity\\(|@Table|@Column|JdbcTemplate|DataSource|Repository" -g "src/main/java/**/*.java" > analysis/db_uses.txt || true

echo "[*] Done. Outputs in analysis/ + deps.txt"
