@echo off
setlocal
cd /d "%~dp0"
echo STEM Myanmar - Local learning preview
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo Flask is not installed. Install prerequisites once before offline use:
    echo python -m pip install -r requirements.txt
    pause
    exit /b 1
)
if not exist ".env" (
    if not defined ARP_FACILITATOR_PASSWORD (
        echo First-time facilitator setup. Choose a private password.
        python scripts\setup_facilitator_login.py
        if errorlevel 1 exit /b 1
    )
)
echo Learner home: http://127.0.0.1:5001
echo Facilitator centre: http://127.0.0.1:5001/facilitator
echo Kolibri is optional and must be started separately if installed.
echo This preview is not authorised for research data collection.
python server.py
pause
