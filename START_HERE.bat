@echo off
cd /d "%~dp0"
echo ============================================================
echo   PD-HalluBench - running the experiment
echo ============================================================
echo.
where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install it from https://www.python.org and tick "Add Python to PATH".
  pause
  exit /b 1
)
echo Installing the Python packages this needs (only slow the first time)...
python -m pip install --quiet --disable-pip-version-check -r requirements.txt
echo.
python run_all.py
echo.
pause
