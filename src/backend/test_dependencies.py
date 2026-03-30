#!/usr/bin/env python3
"""Quick test to verify all dependencies are installed"""

import sys

def test_imports():
    """Test if all required modules can be imported"""
    modules = [
        ("fastapi", "FastAPI"),
        ("uvicorn", "Uvicorn"),
        ("sqlalchemy", "SQLAlchemy"),
        ("pydantic", "Pydantic"),
        ("jwt", "PyJWT"),
        ("bcrypt", "bcrypt"),
        ("dotenv", "python-dotenv"),
    ]
    
    print("Testing Python dependencies...\n")
    
    failed = []
    for module_name, display_name in modules:
        try:
            __import__(module_name)
            print(f"✓ {display_name}")
        except ImportError as e:
            print(f"✗ {display_name}: {str(e)}")
            failed.append(display_name)
    
    print()
    if not failed:
        print("✓ All dependencies are installed correctly!")
        return 0
    else:
        print(f"✗ {len(failed)} package(s) missing: {', '.join(failed)}")
        print("\nTo install missing packages, run:")
        print("  pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(test_imports())
