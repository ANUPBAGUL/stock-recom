@echo off
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Running tests...
python -m pytest test_common.py test_api.py -v

echo.
echo Test run complete!
