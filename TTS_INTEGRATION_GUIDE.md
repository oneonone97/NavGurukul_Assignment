# TTS Integration Guide

## Quick Start: Adding TTS to Your Interview System

### Step 1: Install Dependencies

Add to `requirements.txt`:
```txt
# TTS Dependencies
pyttsx3>=2.90          # Offline TTS (recommended for local use)
gtts>=2.5.0            # Google TTS (requires internet)
pygame>=2.5.0           # Audio playback
```

Or for OpenAI TTS (already included):
```txt
openai>=1.0.0           # Already in requirements.txt
```

### Step 2: Update Interviewer to Use TTS

**File: `src/interview/interviewer.py`**

Add import at the top:
```python
from ..speech.text_to_speech import TextToSpeech
```

Add TTS initialization in `__init__`:
```python
def __init__(self):
    # ... existing code ...
    self.text_to_speech: Optional[TextToSpeech] = None
```

Add TTS initialization in `initialize()`:
```python
async def initialize(self):
    # ... existing code ...
    
    # Initialize TTS (choose method: "openai", "pyttsx3", or "gtts")
    # Option 1: OpenAI TTS (requires API key, best quality)
    # from config.settings import settings
    # self.text_to_speech = TextToSpeech(
    #     method="openai",
    #     api_key=settings.OPENAI_API_KEY
    # )
    
    # Option 2: pyttsx3 (offline, free, no internet needed)
    self.text_to_speech = TextToSpeech(method="pyttsx3")
    
    # Option 3: gTTS (Google TTS, requires internet)
    # self.text_to_speech = TextToSpeech(method="gtts")
```

Update `_ask_question()` method:
```python
async def _ask_question(self, question: Any):
    """Ask a question and update session"""
    if not self.current_session:
        return

    from .session import InterviewQuestion

    interview_question = InterviewQuestion(
        id=str(uuid.uuid4()),
        question_text=question.question,
        question_type=question.question_type.value,
        asked_at=datetime.now()
    )

    self.current_session.add_question(interview_question)
    self.current_session.current_state = InterviewState.QUESTIONING

    # NEW: Convert question to speech and play it
    if self.text_to_speech:
        logger.info("Speaking question...")
        await self.text_to_speech.speak(question.question)
        logger.info("Question spoken successfully")

    # Notify callback
    if self.on_question_asked:
        await self._call_callback(self.on_question_asked, question.question)

    logger.info(f"Asked question: {question.question[:50]}...")
```

### Step 3: Test TTS

Create a test file `test_tts.py`:
```python
import asyncio
from src.speech.text_to_speech import TextToSpeech

async def test_tts():
    # Test pyttsx3 (offline)
    tts = TextToSpeech(method="pyttsx3")
    await tts.speak("Hello, this is a test of the text to speech system.")
    
    # Test OpenAI TTS (if you have API key)
    # tts_openai = TextToSpeech(method="openai", api_key="your-api-key")
    # await tts_openai.speak("Hello, this is OpenAI TTS.")

if __name__ == "__main__":
    asyncio.run(test_tts())
```

### Step 4: Run and Test

```bash
# Install dependencies
pip install pyttsx3 pygame gtts

# Test TTS
python test_tts.py

# Run the interview system
python start.py
```

## TTS Method Comparison

| Method | Quality | Speed | Internet | Cost | Best For |
|--------|---------|-------|----------|------|----------|
| **OpenAI TTS** | ⭐⭐⭐⭐⭐ | Fast | Required | Paid | Production, high quality |
| **pyttsx3** | ⭐⭐⭐ | Fast | Not needed | Free | Local development, offline |
| **gTTS** | ⭐⭐⭐⭐ | Medium | Required | Free | Good quality, free |

## Recommended Setup

**For Development:**
- Use `pyttsx3` (offline, free, no API key needed)

**For Production:**
- Use `OpenAI TTS` (best quality, natural voice)

## Troubleshooting

### pyttsx3 Issues on Windows
```bash
# Install additional dependencies
pip install pywin32
```

### pygame Audio Issues
```bash
# On Linux, install system dependencies
sudo apt-get install python3-pygame
```

### OpenAI TTS API Key
Make sure your OpenAI API key is set in environment variables or config:
```python
import os
os.environ["OPENAI_API_KEY"] = "your-key-here"
```

## Complete Example

See `src/speech/text_to_speech.py` for the full implementation with all three methods.

