@echo off
cd /d "%~dp0"
echo.
echo ============================================
echo  MGT590 Offline-First STEM Platform
echo ============================================
echo.
set "KOLIBRI_HOME=%~dp0kolibri-data"
set "ARP_PORT=5001"
where kolibri >nul 2>&1
if %ERRORLEVEL% equ 0 (
    kolibri status >nul 2>&1
    if errorlevel 1 (
        echo [1] Starting Kolibri at http://localhost:8080...
        kolibri start --background --no-input
        if errorlevel 1 (
            echo.
            echo WARNING: Kolibri did not start. Check the Kolibri logs in kolibri-data\logs.
        )
    ) else (
        echo [1] Kolibri is already running at http://localhost:8080.
    )
) else (
    echo [1] Kolibri command not found. Start Kolibri separately if installed.
)
echo.
echo [2] Installing Python dependencies...
pip install -r requirements.txt
if %ERRORLEVEL% neq 0 (
    echo.
    echo ERROR: Failed to install dependencies.
    pause
    exit /b 1
)
echo.
echo [3] Starting research dashboard at http://localhost:%ARP_PORT%
echo    Open learner home: http://127.0.0.1:%ARP_PORT%
echo    Open staff dashboard: http://127.0.0.1:%ARP_PORT%/research (staff login required)
echo    Press Ctrl+C to stop the server.
echo.
python server.py
pause
