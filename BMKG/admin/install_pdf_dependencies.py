#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Install dependencies untuk PDF export functionality
"""

import subprocess
import sys

def install_package(package):
    """Install package menggunakan pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ {package} berhasil diinstall")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing {package}: {e}")
        return False

def main():
    """Install semua dependencies yang diperlukan"""
    print("📦 Installing PDF Export Dependencies...")
    print("=" * 50)
    
    # Dependencies untuk PDF export
    packages = [
        "reportlab",  # Untuk membuat PDF
        "pandas",     # Untuk data manipulation (sudah ada)
    ]
    
    success_count = 0
    total_packages = len(packages)
    
    for package in packages:
        print(f"Installing {package}...")
        if install_package(package):
            success_count += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Results:")
    print(f"   Total packages: {total_packages}")
    print(f"   Success: {success_count}")
    print(f"   Failed: {total_packages - success_count}")
    
    if success_count == total_packages:
        print("\n🎉 All dependencies installed successfully!")
        print("PDF export functionality is ready to use.")
    else:
        print("\n⚠️  Some packages failed to install.")
        print("Please install them manually:")
        for package in packages:
            print(f"   pip install {package}")

if __name__ == "__main__":
    main()
