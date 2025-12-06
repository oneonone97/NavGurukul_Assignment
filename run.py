#!/usr/bin/env python3
"""
Main application runner for AI Interviewer
"""

import os
import sys
import subprocess

def main():
    """Run the AI Interviewer application"""

    # Check if we're in the right directory
    if not os.path.exists('src') or not os.path.exists('requirements.txt'):
        print("❌ Error: Please run this script from the project root directory")
        print(f"Current directory: {os.getcwd()}")
        return 1

    # Add current directory to Python path
    project_root = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, project_root)

    # Check if basic dependencies are installed
    try:
        import uvicorn
        import fastapi
    except ImportError:
        print("❌ Missing FastAPI dependencies. Installing...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'fastapi', 'uvicorn'])
            print("✅ Basic dependencies installed")
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies. Please run: pip install fastapi uvicorn")
            return 1

    print("🚀 Starting AI Interviewer...")
    print("📱 Backend API: http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/docs")
    print("🔄 Reload enabled - changes will restart server")
    print()

    try:
        # Import the app directly to ensure proper initialization
        from src.main import app
        print("✅ Successfully imported application")

        # Run uvicorn directly
        import uvicorn

        reload_enabled = '--reload' in sys.argv or len(sys.argv) > 1

        uvicorn.run(
            "src.main:app",
            host="0.0.0.0",
            port=8000,
            reload=reload_enabled,
            log_level="info"
        )

    except KeyboardInterrupt:
        print("\n👋 Shutting down AI Interviewer...")
        return 0
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start server: {e}")
        print("💡 Try installing all dependencies: pip install -r requirements.txt")
        return 1
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
