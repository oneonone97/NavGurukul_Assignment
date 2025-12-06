"""
Speech transcription using OpenAI Whisper
"""

try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False
    whisper = None

import numpy as np
import asyncio
from typing import Optional, Dict, List, Callable
import logging
import io
import wave
from concurrent.futures import ThreadPoolExecutor

logger = logging.getLogger(__name__)


class SpeechTranscription:
    """Handles speech-to-text transcription using Whisper"""

    def __init__(self, model_size: str = "base", device: str = "cpu"):
        self.model_size = model_size
        self.device = device
        self.model = None
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.is_initialized = False

    async def initialize(self):
        """Load the Whisper model asynchronously"""
        if self.is_initialized:
            return

        if not WHISPER_AVAILABLE:
            logger.warning("OpenAI Whisper not available. Speech transcription will be disabled.")
            self.is_initialized = True  # Mark as initialized to avoid repeated attempts
            return

        try:
            logger.info(f"Loading Whisper model: {self.model_size}")
            loop = asyncio.get_event_loop()
            self.model = await loop.run_in_executor(
                self.executor,
                lambda: whisper.load_model(self.model_size, device=self.device)
            )
            self.is_initialized = True
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise

    def _transcribe_audio(self, audio_data: bytes, language: str = "en") -> Dict:
        """Transcribe audio data using Whisper"""
        if not WHISPER_AVAILABLE:
            return {"text": "", "error": "OpenAI Whisper not installed"}

        if not self.is_initialized or not self.model:
            return {"text": "", "error": "Model not initialized"}

        try:
            # Convert bytes to numpy array
            audio_array = self._bytes_to_audio_array(audio_data)

            if audio_array is None:
                return {"text": "", "error": "Invalid audio data"}

            # Perform transcription
            result = self.model.transcribe(
                audio_array,
                language=language,
                fp16=False,  # Disable FP16 for CPU
                verbose=False
            )

            return {
                "text": result["text"].strip(),
                "language": result.get("language", language),
                "confidence": self._calculate_confidence(result),
                "segments": result.get("segments", []),
                "duration": len(audio_array) / 16000.0  # Assuming 16kHz sample rate
            }

        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return {"text": "", "error": str(e)}

    def _bytes_to_audio_array(self, audio_bytes: bytes) -> Optional[np.ndarray]:
        """Convert WAV bytes to numpy array"""
        try:
            # Read WAV from bytes
            wav_buffer = io.BytesIO(audio_bytes)
            with wave.open(wav_buffer, 'rb') as wav_file:
                # Get audio parameters
                n_channels = wav_file.getnchannels()
                sample_width = wav_file.getsampwidth()
                frame_rate = wav_file.getframerate()
                n_frames = wav_file.getnframes()

                # Read audio data
                audio_data = wav_file.readframes(n_frames)

                # Convert to numpy array
                if sample_width == 2:  # 16-bit
                    audio_array = np.frombuffer(audio_data, dtype=np.int16)
                elif sample_width == 4:  # 32-bit
                    audio_array = np.frombuffer(audio_data, dtype=np.int32)
                else:
                    return None

                # Convert to float32 and normalize
                audio_array = audio_array.astype(np.float32)
                if sample_width == 2:
                    audio_array /= 32768.0
                elif sample_width == 4:
                    audio_array /= 2147483648.0

                # Convert stereo to mono if necessary
                if n_channels == 2:
                    audio_array = audio_array.reshape(-1, 2).mean(axis=1)

                # Resample to 16kHz if necessary
                if frame_rate != 16000:
                    audio_array = self._resample_audio(audio_array, frame_rate, 16000)

                return audio_array

        except Exception as e:
            logger.error(f"Audio conversion error: {e}")
            return None

    def _resample_audio(self, audio: np.ndarray, orig_sr: int, target_sr: int) -> np.ndarray:
        """Simple audio resampling (basic implementation)"""
        # This is a very basic resampling. In production, use librosa or similar
        ratio = target_sr / orig_sr
        new_length = int(len(audio) * ratio)
        return np.interp(
            np.linspace(0, len(audio) - 1, new_length),
            np.arange(len(audio)),
            audio
        )

    def _calculate_confidence(self, result: Dict) -> float:
        """Calculate overall confidence from Whisper result"""
        segments = result.get("segments", [])

        if not segments:
            return 0.0

        # Average confidence across all segments
        confidences = [seg.get("confidence", 0) for seg in segments if "confidence" in seg]

        if not confidences:
            return 0.5  # Default confidence if not available

        return sum(confidences) / len(confidences)

    async def transcribe(self, audio_data: bytes, language: str = "en") -> Dict:
        """Async transcription of audio data"""
        if not self.is_initialized:
            await self.initialize()

        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor,
            self._transcribe_audio,
            audio_data,
            language
        )

    async def transcribe_stream(self, audio_chunks: List[bytes], language: str = "en") -> Dict:
        """Transcribe multiple audio chunks and combine results"""
        if not audio_chunks:
            return {"text": "", "error": "No audio chunks provided"}

        # Transcribe each chunk
        transcriptions = []
        for chunk in audio_chunks:
            result = await self.transcribe(chunk, language)
            if result.get("text"):
                transcriptions.append(result)

        if not transcriptions:
            return {"text": "", "error": "No successful transcriptions"}

        # Combine results
        combined_text = " ".join([t["text"] for t in transcriptions])
        avg_confidence = sum([t.get("confidence", 0) for t in transcriptions]) / len(transcriptions)

        return {
            "text": combined_text,
            "confidence": avg_confidence,
            "segments": [seg for t in transcriptions for seg in t.get("segments", [])],
            "language": transcriptions[0].get("language", language),
            "chunk_count": len(transcriptions)
        }

    async def get_supported_languages(self) -> List[str]:
        """Get list of supported languages"""
        if not WHISPER_AVAILABLE:
            return ["en"]  # Default fallback

        if not self.is_initialized:
            await self.initialize()

        # Whisper supports many languages
        return [
            "en", "es", "fr", "de", "it", "pt", "ru", "ja", "zh", "ko",
            "ar", "hi", "bn", "pa", "te", "mr", "ta", "ur", "gu", "kn"
        ]

    def __del__(self):
        """Cleanup resources"""
        if self.executor:
            self.executor.shutdown(wait=False)
