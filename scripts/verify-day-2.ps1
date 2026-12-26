$ErrorActionPreference = "Stop"

Write-Host "Checking Python..."
python --version
python -m pip --version

Push-Location backend
try {
    python -m pip install -r requirements.txt
    python -m pytest -q
} finally {
    Pop-Location
}

Write-Host "Checking Node..."
Push-Location frontend
try {
    npm --version
    npm install
    npm run build
} finally {
    Pop-Location
}
