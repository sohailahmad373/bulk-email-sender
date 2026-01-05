# Push to GitHub when it's back online
# Repository: https://github.com/sohailahmad373/bulk-email-sender

Write-Host "Pushing to GitHub..." -ForegroundColor Cyan

# Check if remote exists
$remotes = git remote
if ($remotes -notcontains "origin") {
    Write-Host "Adding remote..." -ForegroundColor Yellow
    git remote add origin https://github.com/sohailahmad373/bulk-email-sender.git
}

# Push to main branch
Write-Host "Pushing commits..." -ForegroundColor Yellow
git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✓ Successfully pushed to GitHub!" -ForegroundColor Green
    Write-Host "Repository: https://github.com/sohailahmad373/bulk-email-sender" -ForegroundColor Cyan
} else {
    Write-Host "`n✗ Push failed. GitHub might still be down." -ForegroundColor Red
    Write-Host "Try again later or use the bundle file:" -ForegroundColor Yellow
    Write-Host "  git clone bulk-email-sender.bundle bulk-email-sender" -ForegroundColor Gray
}
