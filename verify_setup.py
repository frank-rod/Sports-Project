#!/usr/bin/env python3
"""
Setup Verification Script
Checks if everything is properly configured
"""

import sys
import os
from pathlib import Path

# Color codes for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_status(message, status):
    """Print colored status message"""
    if status:
        print(f"{GREEN}✓{RESET} {message}")
        return True
    else:
        print(f"{RED}✗{RESET} {message}")
        return False

def print_info(message):
    """Print info message"""
    print(f"{BLUE}ℹ{RESET} {message}")

def print_warning(message):
    """Print warning message"""
    print(f"{YELLOW}⚠{RESET} {message}")

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    is_valid = version.major == 3 and version.minor >= 8
    print_status(f"Python version {version.major}.{version.minor}.{version.micro}", is_valid)
    return is_valid

def check_files():
    """Check if all required files exist"""
    required_files = [
        'main.py',
        'requirements.txt',
        '.env',
        'README.md',
        'src/api_client.py',
        'src/gui.py',
        'src/simulation.py'
    ]

    all_exist = True
    for file in required_files:
        exists = Path(file).exists()
        print_status(f"File: {file}", exists)
        all_exist = all_exist and exists

    return all_exist

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = {
        'requests': 'API calls',
        'pandas': 'Data manipulation',
        'numpy': 'Numerical computing',
        'matplotlib': 'Visualization',
        'dotenv': 'Environment variables'
    }

    all_installed = True
    for package, description in required_packages.items():
        try:
            __import__(package)
            print_status(f"Package: {package} ({description})", True)
        except ImportError:
            print_status(f"Package: {package} ({description})", False)
            all_installed = False

    return all_installed

def check_env_file():
    """Check .env file configuration"""
    if not Path('.env').exists():
        print_status(".env file exists", False)
        return False

    print_status(".env file exists", True)

    # Check if API key is set
    from dotenv import load_dotenv
    load_dotenv()

    api_key = os.getenv('SPORTSDATA_API_KEY')
    has_key = api_key and api_key != 'your_api_key_here'
    print_status(f"API key configured", has_key)

    if has_key:
        print_info(f"API key length: {len(api_key)} characters")

    return has_key

def check_virtual_env():
    """Check if virtual environment exists"""
    venv_exists = Path('venv').exists() and Path('venv/bin/python').exists()
    print_status("Virtual environment exists", venv_exists)

    # Check if we're running in venv
    in_venv = hasattr(sys, 'real_prefix') or (
        hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
    )
    print_status("Running in virtual environment", in_venv)

    return venv_exists

def test_api_connection():
    """Test API connection"""
    try:
        from dotenv import load_dotenv
        load_dotenv()

        sys.path.insert(0, 'src')
        from api_client import SportsDataAPI

        api_key = os.getenv('SPORTSDATA_API_KEY')
        if not api_key:
            print_status("API key loaded", False)
            return False

        print_status("API client imported", True)

        api = SportsDataAPI(api_key)
        print_status("API client initialized", True)

        # Try to get current season (lightweight API call)
        print_info("Testing API connection...")
        season = api.get_current_season()

        if season:
            print_status(f"API connection successful (Season: {season})", True)
            return True
        else:
            print_warning("API call returned no data (might be rate limited)")
            return True  # Connection works, just no data

    except Exception as e:
        print_status(f"API connection failed: {str(e)}", False)
        return False

def main():
    """Main verification function"""
    print("=" * 60)
    print("  Sports Forecast App - Setup Verification")
    print("=" * 60)
    print()

    results = {}

    # Check Python version
    print(f"{BLUE}[1/7] Checking Python Version...{RESET}")
    results['python'] = check_python_version()
    print()

    # Check files
    print(f"{BLUE}[2/7] Checking Required Files...{RESET}")
    results['files'] = check_files()
    print()

    # Check virtual environment
    print(f"{BLUE}[3/7] Checking Virtual Environment...{RESET}")
    results['venv'] = check_virtual_env()
    print()

    # Check dependencies
    print(f"{BLUE}[4/7] Checking Dependencies...{RESET}")
    results['dependencies'] = check_dependencies()
    print()

    # Check .env file
    print(f"{BLUE}[5/7] Checking Environment Configuration...{RESET}")
    results['env'] = check_env_file()
    print()

    # Test API connection
    print(f"{BLUE}[6/7] Testing API Connection...{RESET}")
    results['api'] = test_api_connection()
    print()

    # Summary
    print(f"{BLUE}[7/7] Summary{RESET}")
    print("=" * 60)

    passed = sum(results.values())
    total = len(results)

    print()
    for check, result in results.items():
        status = f"{GREEN}PASS{RESET}" if result else f"{RED}FAIL{RESET}"
        print(f"  {check.upper()}: {status}")

    print()
    print(f"Results: {passed}/{total} checks passed")
    print()

    if passed == total:
        print(f"{GREEN}✓ All checks passed! Your setup is ready.{RESET}")
        print()
        print("To run the application:")
        print(f"  {BLUE}./run.sh{RESET}")
        print("  or")
        print(f"  {BLUE}python main.py{RESET}")
        print()
        return 0
    else:
        print(f"{RED}✗ Some checks failed. Please review the output above.{RESET}")
        print()
        if not results['dependencies']:
            print("To install dependencies:")
            print(f"  {BLUE}pip install -r requirements.txt{RESET}")
        if not results['env']:
            print("To configure API key:")
            print(f"  {BLUE}Edit .env file and add your API key{RESET}")
        print()
        return 1

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print(f"\n{YELLOW}Verification cancelled by user{RESET}")
        sys.exit(1)
    except Exception as e:
        print(f"\n{RED}Error during verification: {e}{RESET}")
        sys.exit(1)
