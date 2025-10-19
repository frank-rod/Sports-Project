@echo off
REM ============================================
REM Sports Forecast - Lanzador para Windows
REM Doble clic para abrir la aplicación
REM ============================================

REM Cambiar al directorio del script (funciona sin importar desde dónde se ejecute)
cd /d "%~dp0"

REM Configurar codificación UTF-8 para caracteres especiales
chcp 65001 >nul 2>&1

REM Clear screen and show banner
cls
echo ==========================================
echo     Sports Forecast - Over/Under
echo ==========================================
echo.

REM Verify Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python 3 is not installed
    echo.
    echo Please install Python 3.8 or higher from:
    echo https://www.python.org/downloads/
    echo.
    echo IMPORTANT: During installation, check the option
    echo "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

echo [OK] Python found
python --version

REM Verify/Create virtual environment
if not exist "venv\" (
    echo.
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo.
        echo ERROR: Could not create virtual environment
        echo.
        echo Verify that Python is correctly installed.
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Verify/Install dependencies
echo Verifying dependencies...
python -c "import requests" >nul 2>&1
if errorlevel 1 (
    echo.
    echo Installing dependencies (this may take 1-2 minutes)...
    pip install --quiet -r requirements.txt
    if errorlevel 1 (
        echo.
        echo ERROR: Could not install dependencies
        echo.
        echo Verify your internet connection and try again.
        pause
        exit /b 1
    )
    echo [OK] Dependencies installed
) else (
    echo [OK] Dependencies verified
)

REM Verify .env file
if not exist ".env" (
    echo.
    echo WARNING: .env file not found
    echo.
    echo Please configure your SportsData.io API key in the .env file
    echo before continuing.
    echo.
    echo See instructions in README.md
    echo.
    pause
    exit /b 1
)

REM Launch application
echo.
echo Starting Sports Forecast...
echo.
echo If the application does not appear, check the taskbar.
echo.

REM Ejecutar la aplicación usando pythonw para evitar ventana de consola adicional
start /wait pythonw main.py

REM Si pythonw no está disponible, usar python normal
if errorlevel 9009 (
    python main.py
)

REM Capturar código de salida
set EXIT_CODE=%errorlevel%

if %EXIT_CODE% neq 0 (
    echo.
    echo ERROR: The application closed with errors.
    echo.
    echo Review the messages above for details.
    echo.
    pause
    exit /b %EXIT_CODE%
)

REM Deactivate virtual environment
call venv\Scripts\deactivate.bat

REM If everything went well, close automatically (comment next line to keep open)
REM pause
