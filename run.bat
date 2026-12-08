@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Python environment is missing. Follow the README setup steps.
    pause
    exit /b 1
)
if not exist ".env" (
    echo Local .env configuration is missing. Copy .env.example and configure SQL Server.
    pause
    exit /b 1
)
if not exist "config\users.json" (
    echo Create your three local accounts first:
    echo .venv\Scripts\python.exe setup_users.py
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -c "import streamlit, pandas, numpy, matplotlib, seaborn, pyodbc, dotenv" >nul 2>&1
if errorlevel 1 (
    echo Project dependencies are missing. Run:
    echo .venv\Scripts\python.exe -m pip install -r requirements.txt
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -m streamlit run app.py --server.address=127.0.0.1
if errorlevel 1 (
    echo RetailPulse exited with an error. See the messages above.
    pause
    exit /b 1
)
