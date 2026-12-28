@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3.12 -m venv .venv
if errorlevel 1 goto fail
call .venv\Scripts\activate.bat
python -m pip install -r local.txt || goto fail
python -m unittest -v || goto fail
python report.py || goto fail
python dashboard.py || goto fail
echo Visit http://127.0.0.1:8000 after the server starts.
python -m uvicorn api:app
exit /b
:fail
echo Check Python 3.12, internet access and that the Excel file is closed.
pause
