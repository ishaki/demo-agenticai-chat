"""
Environment Validation Script
Checks if the environment is properly configured before deployment.
"""

import sys
import os
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    print("Checking Python version...")
    version = sys.version_info

    if version >= (3, 14):
        print(f"❌ FAIL: Python {version.major}.{version.minor}.{version.micro} is NOT supported")
        print("   Python 3.14+ is in pre-release and dependencies are not compatible")
        print("   Please use Python 3.10, 3.11, 3.12, or 3.13")
        return False
    elif version < (3, 10):
        print(f"❌ FAIL: Python {version.major}.{version.minor}.{version.micro} is too old")
        print("   Minimum required: Python 3.10")
        return False
    else:
        print(f"✅ PASS: Python {version.major}.{version.minor}.{version.micro}")
        return True

def check_env_file():
    """Check if .env file exists."""
    print("\nChecking .env file...")
    env_path = Path(".env")
    if not env_path.exists():
        print("❌ FAIL: .env file not found")
        print("   Copy .env.template to .env and configure it")
        return False
    else:
        print("✅ PASS: .env file exists")
        return True

def check_required_packages():
    """Check if critical packages are installed."""
    print("\nChecking required packages...")
    required = [
        ("chainlit", "2.0", "3.0"),  # Allow 2.x
        ("langgraph", "0.2", "1.0"),
        ("sqlalchemy", "2.0", "3.0"),
    ]

    all_ok = True
    for package, min_ver, max_ver in required:
        try:
            __import__(package)
            print(f"✅ PASS: {package} is installed")
        except ImportError:
            print(f"❌ FAIL: {package} is not installed")
            all_ok = False

    return all_ok

def check_directories():
    """Check if required directories exist."""
    print("\nChecking required directories...")
    required_dirs = [
        ("public", "Chainlit static files"),
        (".chainlit", "Chainlit configuration"),
        ("src", "Source code"),
        ("database", "Database scripts"),
    ]

    all_ok = True
    for dir_name, description in required_dirs:
        if Path(dir_name).exists():
            print(f"✅ PASS: {dir_name}/ exists ({description})")
        else:
            print(f"❌ FAIL: {dir_name}/ not found ({description})")
            all_ok = False

    return all_ok

def main():
    """Run all validation checks."""
    print("=" * 60)
    print("PR Agent - Environment Validation")
    print("=" * 60)
    print()

    results = {
        "Python Version": check_python_version(),
        "Environment File": check_env_file(),
        "Required Packages": check_required_packages(),
        "Directory Structure": check_directories(),
    }

    print()
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)

    all_passed = True
    for check_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {check_name}")
        if not passed:
            all_passed = False

    print()
    if all_passed:
        print("✅ All checks passed! Environment is ready.")
        print("   Run: python run_app.py")
        sys.exit(0)
    else:
        print("❌ Some checks failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
