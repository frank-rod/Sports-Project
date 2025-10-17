#!/bin/bash

# Quick start script for Sports Forecast App
# Activates virtual environment and runs the application

echo "==================================="
echo "Sports Forecast GUI - Quick Start"
echo "==================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Error: Virtual environment not found!"
    echo "Please run: python3 -m venv venv"
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if ! python -c "import requests" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Run the application
echo "Starting application..."
echo ""
python main.py

# Deactivate on exit
deactivate
