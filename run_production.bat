@echo off
setlocal
cd /d "%~dp0"
set "MATHPROJECT_ENV=production"

rem Production requires SECRET_KEY. If this window does not have it,
rem read the persistent value from the Windows User environment (HKCU\Environment)
rem so every restart uses the same key and sessions survive restarts.
if not defined SECRET_KEY (
    for /f "tokens=2,*" %%A in ('reg query "HKCU\Environment" /v SECRET_KEY 2^>nul ^| findstr /i "SECRET_KEY"') do set "SECRET_KEY=%%B"
)
if not defined SECRET_KEY (
    echo [ERROR] SECRET_KEY is not set. Set it as a Windows User environment variable first.
    endlocal
    exit /b 1
)

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
"%PY%" scripts\run_production.py
endlocal