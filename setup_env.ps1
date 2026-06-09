# AI Drug Recommendation System — Environment Setup Script
# Run: powershell -ExecutionPolicy Bypass -File setup_env.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " AI Drug Recommendation System Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Create virtual environment
Write-Host "[1/4] Creating virtual environment..." -ForegroundColor Yellow
python -m venv venv
if ($?) {
    Write-Host "  ✅ Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "  ❌ Failed to create virtual environment" -ForegroundColor Red
    exit 1
}

# Step 2: Activate virtual environment
Write-Host "[2/4] Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1
if ($?) {
    Write-Host "  ✅ Virtual environment activated" -ForegroundColor Green
} else {
    Write-Host "  ❌ Failed to activate virtual environment" -ForegroundColor Red
    exit 1
}

# Step 3: Upgrade pip
Write-Host "[3/4] Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip
if ($?) {
    Write-Host "  ✅ Pip upgraded" -ForegroundColor Green
}

# Step 4: Install requirements
Write-Host "[4/4] Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt
if ($?) {
    Write-Host "  ✅ Dependencies installed" -ForegroundColor Green
} else {
    Write-Host "  ⚠️ Some packages may have failed" -ForegroundColor Yellow
}

# Step 5: Download spaCy model
Write-Host "[Extra] Downloading spaCy language model..." -ForegroundColor Yellow
python -m spacy download en_core_web_sm
if ($?) {
    Write-Host "  ✅ spaCy model downloaded" -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Setup Complete!" -ForegroundColor Green
Write-Host " Activate with: .\venv\Scripts\Activate.ps1" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
