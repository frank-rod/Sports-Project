#!/bin/bash
# ===========================================================
#  Sports Forecast Launcher (macOS)
#  Ensures Python 3 is available and dependencies are ready
# ===========================================================

# Get script directory
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo ""
    echo "[ERROR] Python 3 not found!"
    echo "Please install Python 3.8 or higher from https://www.python.org/downloads/"
    echo ""
    read -p "Press Enter to exit..."
    exit 1
fi

echo "Python found:"
python3 --version
echo ""

# Ensure pip works
python3 -m ensurepip --default-pip &> /dev/null

# Install dependencies
echo "Installing required packages if missing..."
python3 -m pip install --upgrade pip --quiet
python3 -m pip install requests pandas numpy matplotlib python-dotenv --quiet

# Launch the app
echo ""
echo "Starting Sports Forecast Application..."
echo "============================================="
python3 "$DIR/main.py"

if [ $? -ne 0 ]; then
    echo ""
    echo "[ERROR] Program exited with an error."
    echo "Check that your .env file contains your SPORTSDATA_API_KEY"
    read -p "Press Enter to exit..."
else
    echo ""
    echo "Program closed normally."
    read -p "Press Enter to exit..."
fi
