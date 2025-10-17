#!/usr/bin/env python3
"""
Over/Under Sports Forecast GUI Application
Main entry point

Author: Sports Forecast Team
Date: 2025
"""

import tkinter as tk
from tkinter import messagebox
import os
import sys
from dotenv import load_dotenv
import logging

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from gui import SportsAppGUI

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def check_dependencies():
    """Check if all required packages are installed"""
    required_packages = [
        'requests', 'pandas', 'numpy', 'matplotlib', 'dotenv'
    ]

    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)

    if missing_packages:
        logger.error(f"Missing packages: {', '.join(missing_packages)}")
        return False

    return True


def load_configuration():
    """Load configuration from .env file"""
    # Load environment variables
    load_dotenv()

    api_key = os.getenv('SPORTSDATA_API_KEY')

    if not api_key:
        logger.error("API key not found in .env file")
        messagebox.showerror(
            "Configuration Error",
            "API key not found!\n\n"
            "Please ensure your .env file exists and contains:\n"
            "SPORTSDATA_API_KEY=your_api_key_here"
        )
        return None

    return api_key


def main():
    """Main application entry point"""
    logger.info("=" * 60)
    logger.info("Starting Over/Under Sports Forecast Application")
    logger.info("=" * 60)

    # Check dependencies
    if not check_dependencies():
        messagebox.showerror(
            "Missing Dependencies",
            "Required packages are missing!\n\n"
            "Please run:\n"
            "pip install -r requirements.txt"
        )
        return

    # Load configuration
    api_key = load_configuration()
    if not api_key:
        return

    try:
        # Create root window
        root = tk.Tk()

        # Set window properties
        root.title("Sports Forecast - Over/Under Predictor")

        # macOS specific settings
        if sys.platform == 'darwin':
            try:
                # Bring window to front on macOS
                os.system('''/usr/bin/osascript -e 'tell app "Finder" to set frontmost of process "Python" to true' ''')
            except Exception:
                pass

        # Initialize and run GUI
        app = SportsAppGUI(root, api_key)
        logger.info("GUI initialized successfully")

        # Start the application
        app.run()

    except KeyboardInterrupt:
        logger.info("Application terminated by user")
    except Exception as e:
        logger.error(f"Application error: {e}", exc_info=True)
        messagebox.showerror(
            "Application Error",
            f"An unexpected error occurred:\n\n{str(e)}\n\n"
            "Check the console for more details."
        )
    finally:
        logger.info("Application shutdown complete")


if __name__ == "__main__":
    main()
