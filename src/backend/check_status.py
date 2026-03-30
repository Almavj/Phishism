#!/usr/bin/env python3
"""
Backend Status Checker
Validates that the Python backend is properly configured and ready to run
"""

import os
import sys
import subprocess
from pathlib import Path

def print_header(text):
    print(f"\n{'='*50}")
    print(f"{text}")
    print('='*50)

def check_python():
    """Check Python version"""
    print_header("🔍 Checking Python")
    version = sys.version
    print(f"✓ Python: {version.split()[0]}")
    if sys.version_info < (3, 9):
        print("✗ ERROR: Python 3.9+ is required")
        return False
    return True

def check_venv():
    """Check if virtual environment exists"""
    print_header("🔍 Checking Virtual Environment")
    venv_path = Path("venv")
    if venv_path.exists():
        python_exe = venv_path / "bin" / "python"
        if python_exe.exists():
            print(f"✓ Virtual environment found at: {venv_path}")
            return True
    print("✗ Virtual environment not found")
    print("  Run: python3 -m venv venv")
    return False

def check_dependencies():
    """Check if all dependencies are installed"""
    print_header("🔍 Checking Dependencies")
    
    required = {
        "fastapi": "FastAPI",
        "uvicorn": "Uvicorn",
        "sqlalchemy": "SQLAlchemy",
        "pydantic": "Pydantic",
        "jwt": "PyJWT",
        "bcrypt": "bcrypt",
        "dotenv": "python-dotenv",
    }
    
    all_ok = True
    for module, display_name in required.items():
        try:
            __import__(module)
            print(f"✓ {display_name}")
        except ImportError:
            print(f"✗ {display_name} NOT installed")
            all_ok = False
    
    return all_ok

def check_config():
    """Check if configuration files exist"""
    print_header("🔍 Checking Configuration")
    
    config_files = {
        ".env": "Environment file",
        "config.py": "Configuration module",
        "database.py": "Database module",
        "main.py": "Main application",
        "requirements.txt": "Dependencies file",
    }
    
    all_ok = True
    for filename, description in config_files.items():
        if os.path.exists(filename):
            print(f"✓ {description}: {filename}")
        else:
            print(f"✗ {description} missing: {filename}")
            all_ok = False
    
    return all_ok

def check_database():
    """Check if database is initialized"""
    print_header("🔍 Checking Database")
    
    db_path = Path("data/phishsim.db")
    if db_path.exists():
        size_mb = db_path.stat().st_size / (1024 * 1024)
        print(f"✓ Database found: {db_path} ({size_mb:.2f} MB)")
        return True
    else:
        print(f"✗ Database not initialized: {db_path}")
        print("  Run: python seed.py")
        return False

def check_imports():
    """Test if critical modules can be imported"""
    print_header("🔍 Checking Python Imports")
    
    try:
        import main
        print("✓ Main application module imports successfully")
        
        import database
        print("✓ Database module imports successfully")
        
        import auth_service
        print("✓ Auth service module imports successfully")
        
        import schemas
        print("✓ Schemas module imports successfully")
        
        return True
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False

def main():
    """Run all checks"""
    print("\n" + "="*50)
    print("PHISHING SIMULATOR - PYTHON BACKEND STATUS CHECK")
    print("="*50)
    
    checks = [
        ("Python Version", check_python),
        ("Virtual Environment", check_venv),
        ("Dependencies", check_dependencies),
        ("Configuration Files", check_config),
        ("Database", check_database),
        ("Python Imports", check_imports),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"✗ Error during check: {e}")
            results.append((name, False))
    
    # Summary
    print_header("📊 SUMMARY")
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    print(f"\n{passed}/{total} checks passed")
    
    if passed == total:
        print("\n✓ All checks passed! The backend is ready to run.")
        print("\nTo start the server, run:")
        print("  source venv/bin/activate")
        print("  uvicorn main:app --reload --host 0.0.0.0 --port 3001")
        return 0
    else:
        print(f"\n✗ {total - passed} check(s) failed. Please review the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
