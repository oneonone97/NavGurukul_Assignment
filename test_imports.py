#!/usr/bin/env python3
"""
Test basic imports to check what dependencies are available
"""

def test_import(module_name, description):
    """Test if a module can be imported"""
    try:
        __import__(module_name)
        print(f"✅ {description}: Available")
        return True
    except ImportError as e:
        print(f"❌ {description}: Missing - {e}")
        return False

def main():
    print("🔍 Testing AI Interviewer Dependencies")
    print("=" * 40)

    # Core Python packages
    test_import("asyncio", "AsyncIO")
    test_import("logging", "Logging")
    test_import("json", "JSON")

    print()

    # AI/ML packages
    test_import("openai", "OpenAI API")
    test_import("transformers", "Transformers (DeepSeek-OCR)")
    test_import("torch", "PyTorch")
    test_import("whisper", "OpenAI Whisper")

    print()

    # Computer Vision
    test_import("cv2", "OpenCV")
    test_import("PIL", "Pillow")
    test_import("numpy", "NumPy")

    print()

    # Audio processing
    test_import("pyaudio", "PyAudio")
    test_import("speech_recognition", "Speech Recognition")

    print()

    # Web framework
    test_import("fastapi", "FastAPI")
    test_import("uvicorn", "Uvicorn")

    print()

    # Data processing
    test_import("pandas", "Pandas")

    print()
    print("💡 To install missing packages, run: pip install -r requirements.txt")

if __name__ == "__main__":
    main()
