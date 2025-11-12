#!/usr/bin/env python3
"""
HydraCompress Launcher - Handles all dependencies gracefully
"""

import subprocess
import sys
import os

def check_and_install(package):
    """Check if package is installed, install if not"""
    try:
        __import__(package)
        return True
    except ImportError:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        return True

def main():
    print("🔮 HydraCompress Launcher")
    print("=" * 50)
    
    # Essential packages
    essential = ['streamlit', 'pandas', 'numpy']
    for pkg in essential:
        check_and_install(pkg)
    
    # Optional but recommended
    optional = ['plotly', 'redis', 'ollama', 'requests', 'scikit-learn']
    for pkg in optional:
        try:
            check_and_install(pkg)
        except:
            print(f"⚠️  {pkg} could not be installed - some features limited")
    
    print("\n✅ Dependencies checked")
    print("\n🚀 Launching HydraCompress...\n")
    
    # Launch the app
    os.system(f"{sys.executable} -m streamlit run standalone_app.py")

if __name__ == "__main__":
    main()