# Live Interview Architecture: OCR, Speech Transcription, and TTS

## Overview

This document explains how the AI Interviewer system implements:
1. **Live Interview Flow** - Real-time interview orchestration
2. **OCR (Optical Character Recognition)** - Extracting text from screen content
3. **Speech Transcription (STT)** - Converting student speech to text
4. **Text-to-Speech (TTS)** - Converting AI questions to audio (needs implementation)

---

## 1. Live Interview Flow

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Interview Session                         │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   Screen     │───▶│     OCR      │───▶│   Content    │  │
│  │   Capture    │    │    Engine    │    │   Analyzer   │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│         │                    │                    │         │
│         └────────────────────┴────────────────────┘         │
│                              │                               │
│                              ▼                               │
│                    ┌─────────────────┐                      │
│                    │ Question Generator│                     │
│                    │   (OpenAI GPT)   │                     │
│                    └─────────────────┘                      │
│                              │                               │
│                              ▼                               │
│                    ┌─────────────────┐                      │
│                    │   TTS Engine    │                      │
│                    │  (Text-to-Speech)│                     │
│                    └─────────────────┘                      │
│                              │                               │
│                              ▼                               │
│                    [Question Audio Played]                   │
│                              │                               │
│                              ▼                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   Speech     │───▶│  Transcription│───▶│  Evaluation  │  │
│  │   Capture    │    │   (Whisper)   │    │   Engine     │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Implementation Flow

**File: `src/interview/interviewer.py`**

1. **Session Initialization**
   ```python
   async def initialize(self):
       # Initialize all components
       self.screen_capture = ScreenCapture(fps=1)
       self.ocr_engine = OCREngine()
       self.speech_capture = SpeechCapture()
       self.speech_transcription = SpeechTranscription()
       self.question_generator = QuestionGenerator()
   ```

2. **Interview Start**
   ```python
   async def start_interview(self, session):
       # Start content collection (screen + OCR)
       self.content_collection_task = asyncio.create_task(self._collect_content())
       
       # Start interview flow (question generation)
       self.interview_flow_task = asyncio.create_task(self._run_interview_flow())
       
       # Start speech capture
       self.speech_capture.start_listening()
   ```

3. **Content Collection Loop**
   - Screen capture runs at 1-2 FPS
   - Each frame is processed through OCR
   - Content is analyzed and stored
   - Questions are generated based on content

4. **Question-Answer Cycle**
   - Generate question from content
   - **TTS: Convert question to speech** (needs implementation)
   - Wait for student response
   - Transcribe response using Whisper
   - Evaluate response
   - Generate follow-up if needed

---

## 2. OCR (Optical Character Recognition)

### How It Works

**File: `src/vision/ocr_engine.py`**

#### Primary Method: DeepSeek-OCR
```python
class OCREngine:
    def __init__(self, model_name="deepseek-ai/DeepSeek-OCR"):
        # Uses HuggingFace transformers pipeline
        self.pipeline = pipeline(
            "image-text-to-text",
            model="deepseek-ai/DeepSeek-OCR",
            device=0 if use_gpu else -1
        )
```

#### Fallback: EasyOCR
If DeepSeek-OCR fails, falls back to EasyOCR:
```python
def _extract_text_easyocr(self, image):
    reader = easyocr.Reader(['en'])
    results = reader.readtext(image)
    # Returns text with confidence scores
```

### Process Flow

1. **Screen Capture** (`src/vision/screen_capture.py`)
   ```python
   # Captures screen at 1-2 FPS using mss library
   screenshot = mss.mss().grab(monitor)
   frame = np.array(screenshot)
   ```

2. **OCR Processing**
   ```python
   # Convert image to base64
   image_base64 = self._image_to_base64(frame)
   
   # Run OCR
   result = self.pipeline(image_base64)
   text = result['generated_text']
   ```

3. **Content Analysis** (`src/vision/content_analyzer.py`)
   ```python
   # Classify content type (code, diagram, slides, etc.)
   analysis = self.content_analyzer.analyze_image(frame, ocr_text)
   # Returns: content_type, key_elements, confidence, description
   ```

### Integration in Interview

**File: `src/interview/interviewer.py` - `_collect_content()` method**

```python
def process_frame_sync(frame):
    # 1. Extract text using OCR
    ocr_result = self.ocr_engine.extract_text_combined(frame)
    
    # 2. Analyze content
    analysis = self.content_analyzer.analyze_image(frame, ocr_result["text"])
    
    # 3. Store in session
    content = PresentationContent(
        text_content=analysis.extracted_text,
        content_type=analysis.content_type.value,
        key_elements=analysis.key_elements
    )
    self.current_session.add_presentation_content(content)
```

### OCR Output Format

```python
{
    "text": "Extracted text from screen",
    "confidence": 85.0,  # 0-100
    "engine": "deepseek" or "easyocr_fallback",
    "detections": 5  # Number of text regions found
}
```

---

## 3. Speech Transcription (STT)

### How It Works

**File: `src/speech/speech_transcription.py`**

#### Technology: OpenAI Whisper

```python
class SpeechTranscription:
    def __init__(self, model_size="base"):
        # Load Whisper model
        self.model = whisper.load_model(model_size, device="cpu")
```

### Process Flow

1. **Audio Capture** (`src/speech/speech_capture.py`)
   ```python
   class SpeechCapture:
       def __init__(self, sample_rate=16000):
           # Uses PyAudio for microphone input
           self.audio = pyaudio.PyAudio()
           self.stream = self.audio.open(
               format=pyaudio.paInt16,
               channels=1,
               rate=16000,
               input=True
           )
   ```

2. **Recording Process**
   ```python
   # Start recording when question is asked
   self.speech_capture.start_recording()
   
   # Wait for speech detection or timeout
   speech_detected = await self.speech_capture.wait_for_speech(timeout=120)
   
   # Stop and get audio data
   audio_data = self.speech_capture.stop_recording()
   ```

3. **Transcription**
   ```python
   # Convert audio bytes to numpy array
   audio_array = self._bytes_to_audio_array(audio_data)
   
   # Transcribe using Whisper
   result = self.model.transcribe(
       audio_array,
       language="en",
       fp16=False
   )
   
   transcription_text = result["text"]
   ```

### Integration in Interview

**File: `src/interview/interviewer.py` - `_wait_for_response()` method**

```python
async def _wait_for_response(self, question):
    # 1. Start recording
    self.speech_capture.start_recording()
    
    # 2. Wait for speech
    await self.speech_capture.wait_for_speech(timeout=120)
    
    # 3. Get audio
    audio_data = self.speech_capture.stop_recording()
    
    # 4. Transcribe
    transcription = await self.speech_transcription.transcribe(audio_data)
    
    # 5. Store response
    self.current_session.update_question_response(
        question.id,
        transcription["text"]
    )
```

### Transcription Output Format

```python
{
    "text": "Student's spoken response",
    "language": "en",
    "confidence": 0.95,  # 0-1
    "segments": [...],  # Word-level timestamps
    "duration": 5.2  # seconds
}
```

---

## 4. Text-to-Speech (TTS) - Implementation Guide

### Current Status
**TTS is NOT currently implemented** in the codebase. Here's how to add it:

### Recommended Implementation

#### Option 1: OpenAI TTS API (Recommended)
```python
# File: src/speech/text_to_speech.py

import openai
from typing import Optional
import io
import logging

logger = logging.getLogger(__name__)

class TextToSpeech:
    """Handles text-to-speech conversion using OpenAI TTS"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.client = openai.OpenAI(api_key=api_key) if api_key else None
        self.voice = "alloy"  # Options: alloy, echo, fable, onyx, nova, shimmer
        self.model = "tts-1"  # or "tts-1-hd" for higher quality
    
    async def speak(self, text: str) -> bytes:
        """Convert text to speech audio"""
        if not self.client:
            logger.warning("OpenAI client not initialized")
            return b""
        
        try:
            response = self.client.audio.speech.create(
                model=self.model,
                voice=self.voice,
                input=text
            )
            
            # Get audio bytes
            audio_bytes = response.content
            return audio_bytes
            
        except Exception as e:
            logger.error(f"TTS error: {e}")
            return b""
    
    async def speak_and_play(self, text: str):
        """Convert text to speech and play it"""
        audio_bytes = await self.speak(text)
        
        if audio_bytes:
            # Play audio using pyaudio or pygame
            import pyaudio
            import wave
            
            # Write to temporary WAV file
            with io.BytesIO(audio_bytes) as audio_file:
                # Play using pyaudio
                wf = wave.open(audio_file, 'rb')
                p = pyaudio.PyAudio()
                
                stream = p.open(
                    format=p.get_format_from_width(wf.getsampwidth()),
                    channels=wf.getnchannels(),
                    rate=wf.getframerate(),
                    output=True
                )
                
                data = wf.readframes(1024)
                while data:
                    stream.write(data)
                    data = wf.readframes(1024)
                
                stream.stop_stream()
                stream.close()
                p.terminate()
```

#### Option 2: pyttsx3 (Offline, Free)
```python
# File: src/speech/text_to_speech.py

import pyttsx3
import asyncio
from concurrent.futures import ThreadPoolExecutor

class TextToSpeech:
    """Offline TTS using pyttsx3"""
    
    def __init__(self):
        self.engine = pyttsx3.init()
        self.executor = ThreadPoolExecutor(max_workers=1)
        
        # Configure voice properties
        self.engine.setProperty('rate', 150)  # Speed
        self.engine.setProperty('volume', 0.9)  # Volume
    
    async def speak(self, text: str):
        """Convert text to speech (synchronous in thread)"""
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            self.executor,
            self.engine.say,
            text
        )
        await loop.run_in_executor(
            self.executor,
            self.engine.runAndWait
        )
```

#### Option 3: gTTS (Google Text-to-Speech)
```python
# File: src/speech/text_to_speech.py

from gtts import gTTS
import io
import pygame
import asyncio

class TextToSpeech:
    """TTS using Google Text-to-Speech"""
    
    async def speak(self, text: str, lang: str = "en"):
        """Convert text to speech"""
        loop = asyncio.get_event_loop()
        
        # Generate speech in thread
        audio_bytes = await loop.run_in_executor(
            None,
            lambda: self._generate_speech(text, lang)
        )
        
        # Play audio
        await self._play_audio(audio_bytes)
    
    def _generate_speech(self, text: str, lang: str) -> bytes:
        tts = gTTS(text=text, lang=lang, slow=False)
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        return audio_buffer.getvalue()
    
    async def _play_audio(self, audio_bytes: bytes):
        pygame.mixer.init()
        pygame.mixer.music.load(io.BytesIO(audio_bytes))
        pygame.mixer.music.play()
        
        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)
```

### Integration into Interview Flow

**Update `src/interview/interviewer.py`:**

```python
# In __init__:
self.text_to_speech: Optional[TextToSpeech] = None

# In initialize():
self.text_to_speech = TextToSpeech()

# In _ask_question():
async def _ask_question(self, question: Any):
    # ... existing code ...
    
    # NEW: Convert question to speech and play
    if self.text_to_speech:
        await self.text_to_speech.speak_and_play(question.question)
    
    logger.info(f"Asked question: {question.question[:50]}...")
```

### Requirements Update

Add to `requirements.txt`:
```txt
# For OpenAI TTS
openai>=1.0.0  # Already included

# For pyttsx3 (offline)
pyttsx3>=2.90

# For gTTS
gtts>=2.5.0
pygame>=2.5.0
```

---

## 5. Complete Interview Flow Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                    INTERVIEW START                           │
└──────────────────────────────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────┐
        │  1. Initialize Components          │
        │     - Screen Capture                │
        │     - OCR Engine                    │
        │     - Speech Capture                │
        │     - Speech Transcription          │
        │     - TTS Engine                    │
        │     - Question Generator            │
        └───────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────┐
        │  2. Start Content Collection       │
        │     Loop:                          │
        │     - Capture screen (1-2 FPS)     │
        │     - Run OCR on frame             │
        │     - Analyze content              │
        │     - Store in session             │
        └───────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────┐
        │  3. Generate Question              │
        │     - Use OpenAI GPT-4             │
        │     - Based on recent content      │
        │     - Context-aware                │
        └───────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────┐
        │  4. Convert Question to Speech    │
        │     - TTS Engine                  │
        │     - Generate audio              │
        │     - Play audio                  │
        └───────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────┐
        │  5. Wait for Student Response      │
        │     - Start recording             │
        │     - Detect speech               │
        │     - Capture audio                │
        └───────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────┐
        │  6. Transcribe Response            │
        │     - Use Whisper                 │
        │     - Convert speech to text      │
        │     - Get confidence score        │
        └───────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────┐
        │  7. Evaluate Response             │
        │     - Use AI evaluation           │
        │     - Score answer                │
        │     - Store evaluation            │
        └───────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────┐
        │  8. Generate Follow-up?            │
        │     - If needed                   │
        │     - Based on response           │
        └───────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────┐
        │  9. Repeat or Complete            │
        │     - Max questions reached?      │
        │     - Generate final report      │
        └───────────────────────────────────┘
```

---

## 6. Key Technologies Used

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **OCR** | DeepSeek-OCR / EasyOCR | Extract text from screen |
| **STT** | OpenAI Whisper | Convert speech to text |
| **TTS** | OpenAI TTS API / pyttsx3 / gTTS | Convert text to speech |
| **Screen Capture** | mss (Multi-Screen Shot) | Capture screen frames |
| **Audio Capture** | PyAudio | Record microphone input |
| **Question Generation** | OpenAI GPT-4 | Generate context-aware questions |
| **Content Analysis** | Custom + OpenAI Vision | Classify and analyze content |

---

## 7. Performance Considerations

### OCR
- **Frame Rate**: 1-2 FPS (to avoid CPU overload)
- **Processing**: Async to avoid blocking
- **Fallback**: EasyOCR if DeepSeek fails

### Speech Transcription
- **Model Size**: "base" (balance between speed and accuracy)
- **Sample Rate**: 16kHz (Whisper standard)
- **Processing**: Async with ThreadPoolExecutor

### TTS
- **Latency**: OpenAI TTS ~1-2 seconds
- **Quality**: Use "tts-1-hd" for better quality
- **Caching**: Cache common phrases

---

## 8. Next Steps to Implement TTS

1. **Choose TTS Library** (recommend OpenAI TTS for quality)
2. **Create `src/speech/text_to_speech.py`** with one of the implementations above
3. **Update `src/interview/interviewer.py`** to use TTS in `_ask_question()`
4. **Add TTS dependencies** to `requirements.txt`
5. **Test TTS** with sample questions
6. **Add audio playback** using PyAudio or pygame

---

## Summary

- **OCR**: ✅ Implemented (DeepSeek-OCR with EasyOCR fallback)
- **STT**: ✅ Implemented (OpenAI Whisper)
- **TTS**: ❌ **Needs Implementation** (see section 4 above)

The system currently captures screen content, extracts text via OCR, generates questions, and transcribes student responses. The missing piece is converting AI-generated questions to speech for audio playback.

