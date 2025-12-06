#!/usr/bin/env python3
"""
Simple launcher for AI Interviewer
Alternative to run.py for easier execution
"""

import os
import sys
import subprocess

def main():
    """Launch the AI Interviewer application"""

    # Check if we're in the right directory
    if not os.path.exists('src') or not os.path.exists('requirements.txt'):
        print("❌ Error: Please run this script from the project root directory")
        return 1

    # Check if dependencies are installed
    try:
        import fastapi
        import uvicorn
    except ImportError:
        print("❌ Missing dependencies. Installing...")
        result = subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'],
                              capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ Failed to install dependencies:")
            print(result.stderr)
            return 1
        print("✅ Dependencies installed")

    # Launch the application
    print("🚀 Starting AI Interviewer...")
    print("📱 Frontend will be available at: http://localhost:3000")
    print("🔌 Backend API will be available at: http://localhost:8000")
    print("📚 API documentation at: http://localhost:8000/docs")
    print()

    try:
        # Use uvicorn to run the app
        os.system(f"{sys.executable} run.py")
    except KeyboardInterrupt:
        print("\n👋 Shutting down AI Interviewer...")
        return 0
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
