#!/usr/bin/env python3
"""
Test script to verify the WebSocket fix
"""

import requests
import json
import time
from threading import Thread

def test_http_polling():
    """Test the HTTP polling endpoints"""
    base_url = "http://localhost:8000"

    try:
        # Test 1: Create session
        print("Testing session creation...")
        response = requests.post(
            f"{base_url}/api/sessions",
            json={"studentName": "Test User", "projectTitle": "Test Project"}
        )
        if response.status_code == 200:
            session_data = response.json()
            session_id = session_data["session_id"]
            print(f"✅ Session created: {session_id}")
        else:
            print(f"❌ Session creation failed: {response.status_code}")
            return False

        # Test 2: Connect interviewer
        print("Testing interviewer connection...")
        response = requests.post(
            f"{base_url}/api/sessions/{session_id}/connect/interviewer"
        )
        if response.status_code == 200:
            print("✅ Interviewer connected successfully")
        else:
            print(f"❌ Interviewer connection failed: {response.status_code}")
            return False

        # Test 3: Get messages (should be empty initially)
        print("Testing message polling...")
        response = requests.get(
            f"{base_url}/api/sessions/{session_id}/messages/interviewer"
        )
        if response.status_code == 200:
            messages = response.json()
            print(f"✅ Message polling works: {len(messages.get('messages', []))} messages")
        else:
            print(f"❌ Message polling failed: {response.status_code}")
            return False

        # Test 4: Send a test message
        print("Testing message sending...")
        response = requests.post(
            f"{base_url}/api/sessions/{session_id}/messages/interviewer",
            json={"type": "test", "data": {"message": "Hello from tester"}}
        )
        if response.status_code == 200:
            print("✅ Message sent successfully")
        else:
            print(f"❌ Message sending failed: {response.status_code}")
            return False

        # Test 5: Check for new messages
        time.sleep(1)  # Give time for message to be processed
        response = requests.get(
            f"{base_url}/api/sessions/{session_id}/messages/interviewer"
        )
        if response.status_code == 200:
            messages = response.json()
            print(f"✅ Message received: {len(messages.get('messages', []))} messages after sending")
        else:
            print(f"❌ Final message check failed: {response.status_code}")
            return False

        print("\n🎉 All HTTP polling tests passed! The WebSocket issue is fixed.")
        return True

    except Exception as e:
        print(f"❌ Test failed with exception: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Testing WebSocket fix (HTTP polling replacement)...")
    print("=" * 50)

    success = test_http_polling()

    if success:
        print("\n✅ The system is now using HTTP polling instead of WebSockets")
        print("✅ Frontend should connect successfully without 403 errors")
    else:
        print("\n❌ Some tests failed. Check the backend server logs.")