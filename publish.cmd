@echo off
setlocal
cd /d "%~dp0"
where gh >nul 2>&1 || goto missing
where git >nul 2>&1 || goto missing
if exist .git goto existing
gh auth status || gh auth login --web --git-protocol https || goto fail
gh auth setup-git || goto fail
gh auth status || goto fail
echo Publish the original demo to a NEW public repository. Only proceed with synthetic data.
choice /m "Publish InvoiceDesk publicly on the account shown by gh auth status"
if errorlevel 2 exit /b
git init -b main || goto fail
git add .github .claude .gitignore .gcloudignore *.py *.txt *.cmd README.md Dockerfile data/*.csv docs InvoiceDesk-Demo.html InvoiceReview.xlsx invoice-review.zip || goto fail
git commit -m "Build invoice reconciliation demo with MCP and Excel reporting" || goto fail
gh repo create InvoiceDesk --public --source=. --remote=origin --push || goto fail
gh repo view --json url --jq .url
pause
exit /b
:missing
echo Install Git and GitHub CLI or follow the GitHub Desktop guide.
pause
exit /b
:existing
echo This folder already has Git history. Open it in GitHub Desktop to publish or push.
pause
exit /b
:fail
echo Review the error above. See the guide for GitHub Desktop instructions.
pause
