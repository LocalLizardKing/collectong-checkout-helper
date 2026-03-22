@echo off
REM Quick launcher for Collectong Bot (Windows)

echo Starting Collectong Bot...
python run.py

if errorlevel 1 (
    echo.
    echo Error: Failed to start the bot
    echo.
    echo Possible solutions:
    echo 1. Make sure Python is installed: python --version
    echo 2. Install dependencies: pip install -r Collectong_Bot\requirements.txt
    echo 3. Check config.json exists in Collectong_Bot folder
    echo.
    pause
)
