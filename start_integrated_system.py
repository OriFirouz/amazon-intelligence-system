#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🚀 INTEGRATED AMAZON INTELLIGENCE SYSTEM
מערכת משולבת עם תיקון התחברות מלא
"""

import os
import sys
import time
import subprocess
import webbrowser
from datetime import datetime

def print_banner():
    """Print system banner"""
    print("\n" + "="*70)
    print("🚀 AMAZON COMPETITIVE INTELLIGENCE SYSTEM")
    print("    Integrated Version with Login Fix")
    print("="*70)

def check_requirements():
    """Check if all required packages are installed"""
    required = [
        'flask',
        'flask-socketio',
        'pandas',
        'selenium',
        'undetected-chromedriver',
        'beautifulsoup4',
        'google-generativeai',
        'Pillow',
        'pytesseract',
        'openpyxl'
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing.append(package)
    
    if missing:
        print("\n⚠️ Missing packages detected:")
        for pkg in missing:
            print(f"  ❌ {pkg}")
        
        print("\n📦 Installing missing packages...")
        for pkg in missing:
            subprocess.run([sys.executable, '-m', 'pip', 'install', pkg])
        
        print("\n✅ All packages installed!")
    else:
        print("✅ All requirements satisfied")

def start_login_system():
    """Start the login system"""
    print("\n🔐 Starting Login System...")
    print("   This will handle Seller Central authentication")
    print("   URL: http://localhost:5002")
    
    # Start login system in background
    login_process = subprocess.Popen(
        [sys.executable, 'login_system_fixed.py'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    time.sleep(3)  # Wait for server to start
    
    # Open browser
    webbrowser.open('http://localhost:5002')
    
    return login_process

def wait_for_login():
    """Wait for user to complete login"""
    print("\n⏳ Waiting for login completion...")
    print("   Please complete the 3-step login process in your browser")
    
    while True:
        try:
            import requests
            response = requests.get('http://localhost:5002/status')
            if response.ok:
                data = response.json()
                if data.get('ready_to_process'):
                    print("\n✅ Login completed successfully!")
                    return True
        except:
            pass
        
        time.sleep(2)

def start_main_system():
    """Start the main intelligence system"""
    print("\n🚀 Starting Main Intelligence System...")
    print("   URL: http://localhost:5001")
    
    # Start main system
    main_process = subprocess.Popen(
        [sys.executable, 'full_competitive_intelligence_enhanced.py'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    time.sleep(3)
    
    # Open browser
    webbrowser.open('http://localhost:5001')
    
    return main_process

def main():
    """Main execution"""
    print_banner()
    
    print("\n🔍 Checking system requirements...")
    check_requirements()
    
    print("\n" + "="*70)
    print("📋 SYSTEM STARTUP SEQUENCE")
    print("="*70)
    
    try:
        # Step 1: Start login system
        print("\n[1/3] Login System")
        login_proc = start_login_system()
        
        # Step 2: Wait for login
        print("\n[2/3] Authentication")
        if wait_for_login():
            
            # Step 3: Start main system
            print("\n[3/3] Main System")
            main_proc = start_main_system()
            
            print("\n" + "="*70)
            print("✅ SYSTEM FULLY OPERATIONAL")
            print("="*70)
            print("\n💡 Instructions:")
            print("  1. Upload your Helium 10 CSV file")
            print("  2. Click 'Start Full Processing'")
            print("  3. Monitor real-time progress")
            print("  4. Download enriched results")
            print("\n⚠️ DO NOT close this terminal!")
            print("="*70)
            
            # Keep running
            try:
                main_proc.wait()
            except KeyboardInterrupt:
                print("\n\n🛑 Shutting down systems...")
                login_proc.terminate()
                main_proc.terminate()
                print("✅ Shutdown complete")
                
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
