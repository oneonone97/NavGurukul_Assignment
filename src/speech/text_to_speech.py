"""
Text-to-Speech (TTS) functionality for converting AI questions to audio
"""

import logging
import asyncio
from typing import Optional
from concurrent.futures import ThreadPoolExecutor
import io

logger = logging.getLogger(__name__)

# Try to import OpenAI TTS
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# Try to import pyttsx3 for offline TTS
try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False

# Try to import gTTS
try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

# Try to import pygame for audio playback
try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False


class TextToSpeech:
    """
    Handles text-to-speech conversion using multiple backends:
    1. OpenAI TTS API (recommended, requires API key)
    2. pyttsx3 (offline, free, no internet required)
    3. gTTS (Google TTS, requires internet)
    """

    def __init__(self, 
                 method: str = "openai",
                 api_key: Optional[str] = None,
                 voice: str = "alloy"):
        """
        Initialize TTS engine
        
        Args:
            method: "openai", "pyttsx3", or "gtts"
            api_key: OpenAI API key (required for OpenAI method)
            voice: Voice to use (for OpenAI: alloy, echo, fable, onyx, nova, shimmer)
        """
        self.method = method
        self.api_key = api_key
        self.voice = voice
        self.executor = ThreadPoolExecutor(max_workers=1)
        
        # Initialize based on method
        if method == "openai":
            self._init_openai()
        elif method == "pyttsx3":
            self._init_pyttsx3()
        elif method == "gtts":
            self._init_gtts()
        else:
            logger.warning(f"Unknown TTS method: {method}. Falling back to pyttsx3")
            self.method = "pyttsx3"
            self._init_pyttsx3()

    def _init_openai(self):
        """Initialize OpenAI TTS"""
        if not OPENAI_AVAILABLE:
            logger.warning("OpenAI not available. Falling back to pyttsx3")
            self.method = "pyttsx3"
            self._init_pyttsx3()
            return

        if not self.api_key:
            logger.warning("OpenAI API key not provided. Falling back to pyttsx3")
            self.method = "pyttsx3"
            self._init_pyttsx3()
            return

        try:
            self.client = openai.OpenAI(api_key=self.api_key)
            self.model = "tts-1"  # or "tts-1-hd" for higher quality
            logger.info("OpenAI TTS initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI TTS: {e}")
            self.method = "pyttsx3"
            self._init_pyttsx3()

    def _init_pyttsx3(self):
        """Initialize pyttsx3 (offline TTS)"""
        if not PYTTSX3_AVAILABLE:
            logger.error("pyttsx3 not available. Please install: pip install pyttsx3")
            self.engine = None
            return

        try:
            self.engine = pyttsx3.init()
            # Configure voice properties
            self.engine.setProperty('rate', 150)  # Speed (words per minute)
            self.engine.setProperty('volume', 0.9)  # Volume (0.0 to 1.0)
            
            # Try to set a better voice if available
            voices = self.engine.getProperty('voices')
            if voices:
                # Prefer female voice if available
                for voice in voices:
                    if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                        self.engine.setProperty('voice', voice.id)
                        break
            
            logger.info("pyttsx3 TTS initialized successfully")
        except ImportError as e:
            # Handle missing Windows dependencies
            if 'pywintypes' in str(e) or 'win32' in str(e).lower():
                logger.warning(f"pyttsx3 requires pywin32 on Windows. Install with: pip install pywin32")
                logger.warning("Falling back to gTTS or disabling TTS")
                self.engine = None
                # Try to fallback to gTTS if available
                if GTTS_AVAILABLE and PYGAME_AVAILABLE:
                    logger.info("Attempting to use gTTS as fallback")
                    self.method = "gtts"
                    self._init_gtts()
                else:
                    logger.warning("TTS will be disabled. Questions will be text-only.")
            else:
                logger.error(f"Failed to initialize pyttsx3: {e}")
                self.engine = None
        except Exception as e:
            logger.error(f"Failed to initialize pyttsx3: {e}")
            self.engine = None
            # Try fallback to gTTS
            if GTTS_AVAILABLE and PYGAME_AVAILABLE:
                logger.info("Attempting to use gTTS as fallback")
                self.method = "gtts"
                self._init_gtts()

    def _init_gtts(self):
        """Initialize gTTS (Google Text-to-Speech)"""
        if not GTTS_AVAILABLE:
            logger.warning("gTTS not available. Falling back to pyttsx3")
            self.method = "pyttsx3"
            self._init_pyttsx3()
            return

        if not PYGAME_AVAILABLE:
            logger.warning("pygame not available for audio playback. Falling back to pyttsx3")
            self.method = "pyttsx3"
            self._init_pyttsx3()
            return

        logger.info("gTTS initialized successfully")

    async def speak(self, text: str) -> bool:
        """
        Convert text to speech and play it
        
        Args:
            text: Text to convert to speech
            
        Returns:
            True if successful, False otherwise
        """
        if not text or not text.strip():
            return False

        try:
            if self.method == "openai":
                return await self._speak_openai(text)
            elif self.method == "pyttsx3":
                return await self._speak_pyttsx3(text)
            elif self.method == "gtts":
                return await self._speak_gtts(text)
            else:
                logger.error(f"Unknown TTS method: {self.method}")
                return False
        except Exception as e:
            logger.error(f"TTS error: {e}")
            return False

    async def _speak_openai(self, text: str) -> bool:
        """Speak using OpenAI TTS API"""
        try:
            # Generate speech
            response = self.client.audio.speech.create(
                model=self.model,
                voice=self.voice,
                input=text
            )

            # Get audio bytes
            audio_bytes = response.content

            # Play audio
            await self._play_audio_bytes(audio_bytes)
            return True

        except Exception as e:
            logger.error(f"OpenAI TTS error: {e}")
            return False

    async def _speak_pyttsx3(self, text: str) -> bool:
        """Speak using pyttsx3 (offline)"""
        if not self.engine:
            return False

        try:
            loop = asyncio.get_event_loop()
            
            # Run in executor to avoid blocking
            await loop.run_in_executor(
                self.executor,
                self._speak_pyttsx3_sync,
                text
            )
            return True

        except Exception as e:
            logger.error(f"pyttsx3 TTS error: {e}")
            return False

    def _speak_pyttsx3_sync(self, text: str):
        """Synchronous pyttsx3 speech (runs in thread)"""
        self.engine.say(text)
        self.engine.runAndWait()

    async def _speak_gtts(self, text: str) -> bool:
        """Speak using Google TTS"""
        try:
            loop = asyncio.get_event_loop()

            # Generate speech in thread
            audio_bytes = await loop.run_in_executor(
                self.executor,
                self._generate_gtts_speech,
                text
            )

            if audio_bytes:
                # Play audio
                await self._play_audio_bytes(audio_bytes)
                return True
            return False

        except Exception as e:
            logger.error(f"gTTS error: {e}")
            return False

    def _generate_gtts_speech(self, text: str) -> bytes:
        """Generate speech using gTTS (synchronous)"""
        tts = gTTS(text=text, lang='en', slow=False)
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        return audio_buffer.getvalue()

    async def _play_audio_bytes(self, audio_bytes: bytes):
        """Play audio bytes using pygame"""
        if not PYGAME_AVAILABLE:
            logger.warning("pygame not available for audio playback")
            return

        try:
            # Initialize pygame mixer
            pygame.mixer.init()
            
            # Load audio from bytes
            audio_buffer = io.BytesIO(audio_bytes)
            pygame.mixer.music.load(audio_buffer)
            
            # Play audio
            pygame.mixer.music.play()
            
            # Wait for playback to complete
            while pygame.mixer.music.get_busy():
                await asyncio.sleep(0.1)
            
            # Cleanup
            pygame.mixer.quit()

        except Exception as e:
            logger.error(f"Audio playback error: {e}")

    def get_available_methods(self) -> list:
        """Get list of available TTS methods"""
        methods = []
        
        if OPENAI_AVAILABLE:
            methods.append("openai")
        if PYTTSX3_AVAILABLE:
            methods.append("pyttsx3")
        if GTTS_AVAILABLE and PYGAME_AVAILABLE:
            methods.append("gtts")
        
        return methods

    def __del__(self):
        """Cleanup resources"""
        if hasattr(self, 'executor'):
            self.executor.shutdown(wait=False)

