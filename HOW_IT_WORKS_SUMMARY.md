# How Live Interview, OCR, and TTS Work - Summary

## 🎯 Quick Answer

### 1. **Live Interview Flow**
The system orchestrates a complete interview by:
- Capturing screen content in real-time
- Extracting text using OCR
- Generating AI questions based on content
- Speaking questions using TTS
- Listening to student responses
- Transcribing speech to text
- Evaluating responses

### 2. **OCR (Optical Character Recognition)**
**How it works:**
1. Screen is captured at 1-2 frames per second using `mss` library
2. Each frame is processed through **DeepSeek-OCR** (or EasyOCR fallback)
3. Text is extracted and analyzed to determine content type (code, diagram, slides, etc.)
4. Content is stored and used to generate context-aware questions

**Technology:** DeepSeek-OCR (primary) + EasyOCR (fallback)

**Location:** `src/vision/ocr_engine.py`

### 3. **Speech Transcription (STT)**
**How it works:**
1. Microphone captures audio using PyAudio
2. Audio is recorded when student speaks
3. **OpenAI Whisper** model transcribes speech to text
4. Transcription is stored and evaluated

**Technology:** OpenAI Whisper (base model)

**Location:** `src/speech/speech_transcription.py`

### 4. **Text-to-Speech (TTS)**
**How it works:**
1. AI generates a question (text)
2. TTS engine converts text to audio
3. Audio is played through speakers
4. Student hears the question

**Technology:** 
- **OpenAI TTS** (best quality, requires API key)
- **pyttsx3** (offline, free, no internet)
- **gTTS** (Google TTS, free, requires internet)

**Location:** `src/speech/text_to_speech.py` (newly created)

**Status:** ✅ Implementation provided, needs integration

---

## 📋 Detailed Flow

### Step-by-Step Interview Process

```
1. START INTERVIEW
   ↓
2. Screen Capture Starts (1-2 FPS)
   ↓
3. OCR Extracts Text from Screen
   ↓
4. Content Analyzer Classifies Content
   ↓
5. Question Generator Creates Question
   ↓
6. TTS Converts Question to Speech
   ↓
7. Question Audio Played
   ↓
8. Speech Capture Starts Listening
   ↓
9. Student Speaks Response
   ↓
10. Whisper Transcribes Speech
    ↓
11. Response Evaluated
    ↓
12. Follow-up Question? (Repeat from step 5)
    ↓
13. Interview Complete → Generate Report
```

---

## 🔧 Technical Implementation

### OCR Implementation

**File:** `src/vision/ocr_engine.py`

```python
# Primary: DeepSeek-OCR
pipeline = pipeline(
    "image-text-to-text",
    model="deepseek-ai/DeepSeek-OCR"
)
result = pipeline(image_base64)

# Fallback: EasyOCR
reader = easyocr.Reader(['en'])
results = reader.readtext(image)
```

**Process:**
1. Screen frame captured → numpy array
2. Convert to base64 or PIL Image
3. Run OCR model
4. Extract text with confidence scores
5. Clean and normalize text

### Speech Transcription Implementation

**File:** `src/speech/speech_transcription.py`

```python
# Load Whisper model
model = whisper.load_model("base")

# Transcribe audio
result = model.transcribe(audio_array, language="en")
transcription = result["text"]
```

**Process:**
1. Audio captured via PyAudio (16kHz, mono)
2. Convert bytes to numpy array
3. Run Whisper transcription
4. Get text + confidence + timestamps

### TTS Implementation

**File:** `src/speech/text_to_speech.py` (NEW)

```python
# Option 1: OpenAI TTS
tts = TextToSpeech(method="openai", api_key=api_key)
await tts.speak("Your question here")

# Option 2: pyttsx3 (offline)
tts = TextToSpeech(method="pyttsx3")
await tts.speak("Your question here")

# Option 3: gTTS
tts = TextToSpeech(method="gtts")
await tts.speak("Your question here")
```

**Process:**
1. Text input
2. Generate audio (API call or local synthesis)
3. Play audio through speakers
4. Wait for completion

---

## 📦 Dependencies

### Already Installed
- ✅ `openai` - For OpenAI TTS (if using)
- ✅ `whisper-openai` - For speech transcription
- ✅ `transformers` - For DeepSeek-OCR
- ✅ `easyocr` - OCR fallback
- ✅ `pyaudio` - Audio capture
- ✅ `mss` - Screen capture

### Need to Install (for TTS)
```bash
pip install pyttsx3 pygame gtts
```

Or add to `requirements.txt` (already added):
```txt
pyttsx3>=2.90
gtts>=2.5.0
pygame>=2.5.0
```

---

## 🚀 How to Use

### 1. OCR is Already Working
- Screen capture runs automatically when interview starts
- OCR extracts text from captured frames
- Content is analyzed and stored

### 2. Speech Transcription is Already Working
- Microphone listening starts when interview begins
- Responses are automatically transcribed
- Transcription appears in UI

### 3. TTS Needs Integration

**To add TTS:**

1. **Install dependencies:**
   ```bash
   pip install pyttsx3 pygame gtts
   ```

2. **Update `src/interview/interviewer.py`:**
   ```python
   # Add import
   from ..speech.text_to_speech import TextToSpeech
   
   # In __init__:
   self.text_to_speech = None
   
   # In initialize():
   self.text_to_speech = TextToSpeech(method="pyttsx3")
   
   # In _ask_question():
   if self.text_to_speech:
       await self.text_to_speech.speak(question.question)
   ```

3. **Test:**
   ```python
   python test_tts.py  # Create this file to test
   ```

---

## 📊 Performance

| Component | Speed | Accuracy | Resource Usage |
|-----------|-------|----------|---------------|
| **OCR** | 1-2 FPS | 85-95% | Medium CPU |
| **STT (Whisper)** | Real-time | 90-95% | Medium CPU |
| **TTS (OpenAI)** | 1-2 sec | Excellent | Low (API) |
| **TTS (pyttsx3)** | Instant | Good | Low CPU |
| **TTS (gTTS)** | 2-3 sec | Very Good | Low (API) |

---

## 🎓 Key Files

| File | Purpose |
|------|---------|
| `src/interview/interviewer.py` | Main orchestration |
| `src/vision/ocr_engine.py` | OCR implementation |
| `src/vision/screen_capture.py` | Screen capture |
| `src/speech/speech_transcription.py` | Speech-to-text |
| `src/speech/speech_capture.py` | Audio capture |
| `src/speech/text_to_speech.py` | **Text-to-speech (NEW)** |
| `src/ai/question_generator.py` | Question generation |

---

## ✅ Summary

- **OCR**: ✅ Fully implemented and working
- **STT (Speech Transcription)**: ✅ Fully implemented and working  
- **TTS (Text-to-Speech)**: ✅ Code provided, needs integration

**Next Steps:**
1. Install TTS dependencies: `pip install pyttsx3 pygame gtts`
2. Integrate TTS into `interviewer.py` (see `TTS_INTEGRATION_GUIDE.md`)
3. Test the complete flow

For detailed implementation, see:
- `LIVE_INTERVIEW_ARCHITECTURE.md` - Complete architecture
- `TTS_INTEGRATION_GUIDE.md` - Step-by-step TTS integration
- `src/speech/text_to_speech.py` - TTS implementation

