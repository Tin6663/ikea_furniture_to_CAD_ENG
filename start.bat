@echo off
REM ============================================================
REM IKEA furniture parametric design system - Start the script with one click（Windows）
REM How to use: double click start.bat or run from command line
REM ============================================================

echo.
echo ========================================
echo   IKEA Furniture parametric design system CS10
echo ========================================
echo.

REM ── 1. Detection Python ──────────────────────────────────────────
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [mistake] not found Python，Please install first Python 3.9+
    echo Download address: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo [OK] detected Python:
python --version

REM ── 2. Install dependencies ──────────────────────────────────────────────
echo.
echo [1/3] Installing dependencies（About 2-5 minutes for the first time）...
pip install -q zhipuai pydantic streamlit pandas requests httpx python-dotenv Jinja2 sniffio anyio cadquery
IF %ERRORLEVEL% NEQ 0 (
    echo [warn] Installation of some dependencies failed，try to continue...
)
echo [OK] Dependency installation completed

REM ── 3. Initialize database ──────────────────────────────────────────
echo.
echo [2/3] Initializing parts database...
python data\init_db.py
IF %ERRORLEVEL% NEQ 0 (
    echo [mistake] Database initialization failed
    pause
    exit /b 1
)
echo [OK] Database ready

REM ── 4. start up WebUI ────────────────────────────────────────────
echo.
echo [3/3] Starting WebUI...
echo Browser access: http://localhost:8501
echo according to Ctrl+C Stop service
echo.

python -m streamlit run app.py --server.port 8501
pause
