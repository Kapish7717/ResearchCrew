@echo off
title Auto Research Brief - CrewAI Launcher
echo ========================================================
echo   Auto Research Brief - Startup Script
echo ========================================================
echo.

cd /d "%~dp0"

if exist .venv goto :activate_venv

echo [INFO] Creating local virtual environment (.venv)...
uv venv --python 3.12
if errorlevel 1 goto :venv_error

:activate_venv
echo [INFO] Activating virtual environment...
call .venv\Scripts\activate
if errorlevel 1 goto :activate_error

echo [INFO] Syncing packages with requirements.txt...
uv pip install -r requirements.txt
if errorlevel 1 (
    echo [WARNING] Dependency sync encountered an error. Attempting to proceed.
)

echo [INFO] Launching Streamlit dashboard...
streamlit run app.py
goto :end

:venv_error
echo [ERROR] Failed to create venv. Make sure 'uv' is installed.
pause
exit /b 1

:activate_error
echo [ERROR] Failed to activate virtual environment.
pause
exit /b 1

:end
pause
