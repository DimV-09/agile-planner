@echo off
cd /d C:\temp\agile-planner

echo === Step 1: Init repo ===
git init -b main
git config user.name "DimV-09"
git config user.email "vanind82@gmail.com"

echo === Step 2: Initial commit ===
git add README.md LICENSE .gitignore requirements.txt
git commit -m "chore: init project, license and docs"

echo === Step 3: develop branch ===
git checkout -b develop

echo === Step 4: feature/4.1-db-schema ===
git checkout -b feature/4.1-db-schema
git add src/agile_planner/__init__.py src/agile_planner/db.py
git commit -m "feat(4.1): SQLite data model - tasks and sprints"

echo === Merge 4.1 into develop ===
git checkout develop
git merge --no-ff feature/4.1-db-schema -m "merge: 4.1 data layer"

echo === Step 5: feature/4.2-cli ===
git checkout -b feature/4.2-cli
git add src/agile_planner/core.py src/agile_planner/cli.py src/agile_planner/__main__.py
git commit -m "feat(4.2): business logic and CLI commands"

echo === Merge 4.2 into develop ===
git checkout develop
git merge --no-ff feature/4.2-cli -m "merge: 4.2 business logic and CLI"

echo === Step 6: feature/4.3-analytics ===
git checkout -b feature/4.3-analytics
git add -A
git commit -m "feat(4.3): sprint analytics, tests and CI"

echo === Merge 4.3 into develop ===
git checkout develop
git merge --no-ff feature/4.3-analytics -m "merge: 4.3 analytics and testing"

echo === Step 7: Remote and push ===
git remote add origin https://github.com/ВАШ_ЛОГИН/agile-planner.git
git push -u origin main
git push -u origin develop

echo.
echo === CONFIGURE BRANCH PROTECTION ON GITHUB, THEN PRESS ANY KEY ===
pause

echo === Step 8: Release ===
git checkout -b release/1.0.0
git commit --allow-empty -m "chore(release): prepare v1.0.0"
git checkout main
git merge --no-ff release/1.0.0 -m "release: v1.0.0"
git tag -a v1.0.0 -m "First public release"
git push origin main --tags
git push origin develop

echo === Done. History: ===
git checkout develop
git log --oneline --graph --all
pause