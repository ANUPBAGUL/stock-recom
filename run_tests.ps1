Write-Host "Installing dependencies..." -ForegroundColor Green
pip install -r requirements.txt

Write-Host "`nRunning tests..." -ForegroundColor Green
python -m pytest test_common.py test_api.py -v

Write-Host "`nTest run complete!" -ForegroundColor Green
