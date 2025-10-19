#!/bin/bash

# ============================================
# Sports Forecast - Lanzador para macOS
# Doble clic para abrir la aplicación
# ============================================

# Detectar directorio del script (funciona sin importar desde dónde se ejecute)
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Función para mostrar errores en ventana visual
show_error() {
    osascript -e "tell app \"System Events\" to display dialog \"$1\" buttons {\"OK\"} default button 1 with icon stop with title \"Sports Forecast - Error\""
}

# Función para mostrar mensajes informativos
show_info() {
    osascript -e "tell app \"System Events\" to display dialog \"$1\" buttons {\"OK\"} default button 1 with title \"Sports Forecast\""
}

# Clear screen and show banner
clear
echo "=========================================="
echo "    Sports Forecast - Over/Under"
echo "=========================================="
echo ""

# Verify Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    show_error "Python 3 is not installed.\n\nPlease install Python 3.8 or higher from:\nhttps://www.python.org/downloads/"
    exit 1
fi

echo "[OK] Python 3 found"

# Verify/Create virtual environment
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        show_error "Could not create virtual environment.\n\nVerify that Python 3 is correctly installed."
        exit 1
    fi
    echo "[OK] Virtual environment created"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Verify/Install dependencies
echo "Verifying dependencies..."
if ! python -c "import requests" &> /dev/null; then
    echo ""
    echo "Installing dependencies (this may take 1-2 minutes)..."
    pip install --quiet -r requirements.txt
    if [ $? -ne 0 ]; then
        show_error "Error installing dependencies.\n\nVerify your internet connection and try again."
        exit 1
    fi
    echo "[OK] Dependencies installed"
else
    echo "[OK] Dependencies verified"
fi

# Verify .env file
if [ ! -f ".env" ]; then
    echo ""
    echo "WARNING: .env file not found"
    show_error ".env file not found.\n\nPlease configure your SportsData.io API key in the .env file before continuing.\n\nSee instructions in README.md"
    exit 1
fi

# Launch application
echo ""
echo "Starting Sports Forecast..."
echo ""
echo "If the application does not appear, press Cmd+Tab to find it."
echo ""

# Usar pythonw en macOS para evitar que se muestre el icono de Python en el dock
if command -v pythonw &> /dev/null; then
    pythonw main.py
else
    python main.py
fi

# Capturar código de salida
EXIT_CODE=$?

if [ $EXIT_CODE -ne 0 ]; then
    echo ""
    echo "ERROR: The application closed with errors."
    show_error "The application encountered an error.\n\nCheck the console for details or contact technical support."
fi

# Deactivate virtual environment
deactivate

# Keep window open if there's an error
if [ $EXIT_CODE -ne 0 ]; then
    echo ""
    echo "Press Enter to close this window..."
    read
fi
