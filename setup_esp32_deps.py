#!/usr/bin/env python3
"""
Quick setup script to add httpx to requirements if needed
"""

import subprocess
import sys

def main():
    packages_to_add = [
        "httpx>=0.23.0",
    ]
    
    print("Installing ESP32 integration dependencies...\n")
    
    for package in packages_to_add:
        print(f"Installing: {package}")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
    
    print("\n✓ All dependencies installed!")
    print("\nNext steps:")
    print("1. Configure ESP32 in .env file (see .env.esp32.example)")
    print("2. Run: python test_esp32.py")
    print("3. Start app: uvicorn app.main:app --reload")

if __name__ == "__main__":
    main()
