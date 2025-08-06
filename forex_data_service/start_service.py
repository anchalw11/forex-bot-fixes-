#!/usr/bin/env python3
"""
yfinance Forex Data Service Startup Script
Ensures the service starts properly with all dependencies
"""

import subprocess
import sys
import time
import requests
import os

def check_dependencies():
    """Check if all required Python packages are installed"""
    required_packages = ['flask', 'flask_cors', 'yfinance', 'pandas', 'numpy']
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} is installed")
        except ImportError:
            print(f"❌ {package} is not installed")
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
            print(f"✅ {package} installed successfully")

def start_service():
    """Start the yfinance forex data service"""
    print("🚀 Starting yfinance Forex Data Service...")
    print("📊 Initializing Smart Money Concepts analyzer...")
    
    # Change to the service directory
    service_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(service_dir)
    
    try:
        # Start the Flask application
        process = subprocess.Popen([
            sys.executable, 'app.py'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        # Give the service time to start
        time.sleep(3)
        
        # Check if service is running
        try:
            response = requests.get('http://localhost:5001/api/health', timeout=5)
            if response.status_code == 200:
                print("✅ yfinance service started successfully!")
                print("📡 Service running on http://localhost:5001")
                print("🔄 Real-time data feed active")
                print("📈 Smart Money Concepts analyzer ready")
                return process
            else:
                print(f"❌ Service health check failed: HTTP {response.status_code}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"❌ Service not responding: {e}")
            return None
            
    except Exception as e:
        print(f"❌ Failed to start service: {e}")
        return None

def main():
    """Main startup function"""
    print("=" * 60)
    print("🏦 yfinance Forex Data Service - Professional Edition")
    print("=" * 60)
    
    # Check dependencies
    print("\n📦 Checking dependencies...")
    check_dependencies()
    
    # Start service
    print("\n🚀 Starting service...")
    process = start_service()
    
    if process:
        try:
            print("\n✅ Service is running! Press Ctrl+C to stop.")
            print("\n📋 Available endpoints:")
            print("   GET  /api/health - Health check")
            print("   GET  /api/forex-data?pair=EURUSD - Get real-time price")
            print("   POST /api/analyze-symbol - Generate trading signals")
            print("   GET  /api/multiple-pairs?pairs=EURUSD,GBPUSD - Multiple pairs")
            print("   POST /api/generate-signals - Batch signal generation")
            
            # Wait for the process to complete
            process.wait()
            
        except KeyboardInterrupt:
            print("\n🛑 Shutting down service...")
            process.terminate()
            process.wait()
            print("✅ Service stopped successfully")
    else:
        print("❌ Failed to start service. Check the logs above for details.")
        sys.exit(1)

if __name__ == '__main__':
    main()