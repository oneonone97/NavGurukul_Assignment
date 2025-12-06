# 🤖 AI-Driven Automated Interviewer

An intelligent system that conducts automated technical interviews by analyzing student presentations in real-time, generating contextual questions, and providing comprehensive evaluations.

## 🎯 Features

### Core Capabilities
- **Real-time Screen Analysis**: Captures and analyzes presentation content (code, slides, diagrams, UI)
- **Speech Recognition**: Transcribes student responses using OpenAI Whisper
- **AI Question Generation**: Generates context-aware technical questions using GPT-4
- **Automated Evaluation**: Scores technical depth, clarity, originality, and implementation understanding
- **WebSocket Communication**: Real-time bidirectional communication between interviewer and student
- **Modern React UI**: Professional interface for monitoring and controlling interviews

### Evaluation Criteria
- **Technical Depth** (30%): Understanding of algorithms, data structures, and technical concepts
- **Clarity** (25%): Ability to explain complex concepts clearly and effectively
- **Originality** (25%): Creative problem-solving and innovative approaches
- **Implementation** (20%): Practical coding and deployment knowledge

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React UI      │    │   FastAPI        │    │   React UI      │
│  (Interviewer)  │◄──►│   Backend        │◄──►│   (Student)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                        │                        │
         ▼                        ▼                        ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Screen Capture  │    │ Content Analysis │    │ Speech Capture  │
│   & OCR         │    │   & AI Engine    │    │   & Whisper     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+ (for React frontend)
- OpenAI API Key
- PyTorch 2.0+ (for DeepSeek-OCR model)
- CUDA-compatible GPU (optional, for faster OCR processing)

### Installation

1. **Clone and setup Python environment:**
```bash
git clone <repository-url>
cd ai-interviewer
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Setup React frontend:**
```bash
cd frontend
npm install
cd ..
```

3. **Configure environment variables:**
```bash
# Create .env file
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here  # Optional
```

4. **Install system dependencies (optional):**
```bash
# On Ubuntu/Debian
sudo apt-get install tesseract-ocr

# On macOS
brew install tesseract

# On Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki

**DeepSeek-OCR Setup:**
- The system uses DeepSeek-OCR transformer model for advanced OCR
- GPU acceleration is available if CUDA is installed
- Model will be downloaded automatically on first run (requires internet)
```

### Running the Application

1. **Start the backend:**
```bash
python run.py
```
The FastAPI server will start on http://localhost:8000

2. **Start the frontend:**
```bash
cd frontend
npm start
```
The React app will start on http://localhost:3000

3. **Access the application:**
- Open http://localhost:3000 in your browser
- Create a new interview session
- Start the automated interview process

## 📁 Project Structure

```
ai-interviewer/
├── src/                          # Python backend
│   ├── main.py                   # FastAPI application
│   ├── interview/
│   │   ├── interviewer.py        # Main interviewer logic
│   │   ├── session.py           # Session management
│   │   └── evaluation.py        # Evaluation engine
│   ├── vision/
│   │   ├── screen_capture.py    # Screen capture
│   │   ├── ocr_engine.py        # OCR processing
│   │   └── content_analyzer.py  # Content classification
│   ├── speech/
│   │   ├── speech_capture.py    # Audio capture
│   │   └── speech_transcription.py # Whisper integration
│   ├── ai/
│   │   └── question_generator.py # AI question generation
│   └── ui/
│       └── api.py               # WebSocket endpoints
├── frontend/                     # React frontend
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── pages/              # Page components
│   │   └── App.js              # Main app
│   └── package.json
├── config/
│   └── settings.py              # Configuration
├── requirements.txt             # Python dependencies
└── README.md
```

## 🔧 Configuration

### Environment Variables
```bash
OPENAI_API_KEY=sk-...           # Required for AI features
ANTHROPIC_API_KEY=sk-ant-...    # Optional alternative AI provider
HOST=0.0.0.0                    # Server host
PORT=8000                       # Server port
```

### Interview Settings
- **Max Questions**: 10 per session
- **Question Timeout**: 120 seconds
- **Screen Capture FPS**: 2 frames per second
- **Speech Sample Rate**: 16kHz

## 🎯 Usage Guide

### For Interviewers
1. **Create Session**: Enter student name and project title
2. **Start Interview**: Click "Start Interview" to begin automated process
3. **Monitor Progress**: Watch real-time content analysis, transcription, and evaluation
4. **Manual Control**: Ask custom questions or pause/resume as needed
5. **View Results**: Access detailed evaluation reports and feedback

### For Students
1. **Share Screen**: Present your project with screen sharing enabled
2. **Speak Clearly**: Respond to AI-generated questions naturally
3. **Be Prepared**: Questions adapt based on your presentation content

## 🔍 Technical Details

### AI Models Used
- **OpenAI GPT-4**: Question generation and response evaluation
- **OpenAI Whisper**: Speech-to-text transcription
- **DeepSeek-OCR**: Advanced transformer-based OCR for text extraction
- **Computer Vision**: Content type classification and analysis

### Real-time Processing
- **Screen Capture**: 2 FPS for presentation analysis
- **Speech Processing**: Continuous audio streaming
- **WebSocket Updates**: Sub-second latency for UI updates
- **Content Analysis**: Instant classification of presentation elements

### Evaluation Algorithm
```python
overall_score = (
    technical_depth_score * 0.3 +
    clarity_score * 0.25 +
    originality_score * 0.25 +
    implementation_score * 0.2
)
```

## 🧪 Testing

### Unit Tests
```bash
python -m pytest tests/
```

### Integration Tests
```bash
python -m pytest tests/integration/
```

### Demo Mode
The application includes mock data for testing without full setup:
```bash
python run.py --demo
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- OpenAI for GPT-4 and Whisper models
- FastAPI for the web framework
- React for the frontend framework
- Material-UI for UI components
- Open-source OCR and computer vision libraries

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the troubleshooting guide

---

**Made with ❤️ for revolutionizing technical interviews**
