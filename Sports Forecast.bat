@echo off
REM ===========================================================
REM  Sports Forecast Launcher
REM  Ensures Python 3.14 is used and dependencies are ready
REM ===========================================================

echo Checking Python installation...
where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo [ERROR] Python 3 not found!
    echo Please install Python 3.8 or higher from https://www.python.org/downloads/
    pause
    exit /b
)

echo Python found:
python --version
echo.

REM Ensure pip works
python -m ensurepip --default-pip >nul 2>nul

REM Check and install dependencies
echo Installing required packages if missing...
python -m pip install --upgrade pip
python -m pip install requests pandas numpy matplotlib python-dotenv >nul

REM Launch the app
echo.
echo Starting Sports Forecast Application...
echo =============================================
python "%~dp0main.py"

if errorlevel 1 (
    echo.
    echo [ERROR] Program exited with an error.
    echo Check that your .env file contains your SPORTSDATA_API_KEY
    pause
) else (
    echo.
    echo Program closed normally.
    pause
)
