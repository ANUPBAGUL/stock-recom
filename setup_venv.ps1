Write-Host "Creating virtual environment..." -ForegroundColor Green
python -m venv venv

Write-Host "`nActivating virtual environment..." -ForegroundColor Green
& ".\venv\Scripts\Activate.ps1"

Write-Host "`nInstalling dependencies..." -ForegroundColor Green
pip install --upgrade pip
pip install -r requirements.txt

Write-Host "`nVirtual environment setup complete!" -ForegroundColor Green
Write-Host "`nTo activate the virtual environment in the future, run:" -ForegroundColor Yellow
Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor Cyan
Write-Host "`nTo run tests:" -ForegroundColor Yellow
Write-Host "  python -m pytest test_common.py test_api.py -v" -ForegroundColor Cyan
Write-Host "`nTo start the API server:" -ForegroundColor Yellow
Write-Host "  python -m uvicorn main:app --reload --port 8000" -ForegroundColor Cyan
