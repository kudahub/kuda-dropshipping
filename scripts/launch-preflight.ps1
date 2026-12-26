$ErrorActionPreference = "Stop"

Write-Host "Running local launch preflight..."

Push-Location backend
try {
    python -m pytest -q
} finally {
    Pop-Location
}

Push-Location frontend
try {
    npm run build
} finally {
    Pop-Location
}

Write-Host ""
Write-Host "Preflight only verifies local code."
Write-Host "Supplier, payment, hosting, domain and POPIA approvals remain external blockers."
