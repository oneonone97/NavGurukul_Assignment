#!/usr/bin/env python3
"""
Test script to verify imports work correctly
"""

import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

print(f"Project root: {project_root}")
print(f"Python path includes: {project_root in sys.path}")

# Also add config directory to path
config_path = os.path.join(project_root, 'config')
if config_path not in sys.path:
    sys.path.insert(0, config_path)
    print(f"Added config path: {config_path}")

try:
    print("Testing imports...")
    from src.main import app
    print("✅ Successfully imported FastAPI app")

    from src.interview.interviewer import Interviewer
    print("✅ Successfully imported Interviewer")

    from config.settings import settings
    print("✅ Successfully imported settings")

    print("🎉 All imports successful! Ready to run the server.")

except ImportError as e:
    print(f"❌ Import failed: {e}")
    print("💡 Make sure dependencies are installed: pip install -r requirements.txt")
    sys.exit(1)
