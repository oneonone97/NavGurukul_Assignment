"""
Speech capture functionality for real-time audio recording
"""

import pyaudio
import numpy as np
import threading
import asyncio
import queue
import time
from typing import Optional, Callable, List
import logging
import wave
import io

logger = logging.getLogger(__name__)


class SpeechCapture:
    """Handles real-time speech capture from microphone"""

    def __init__(self,
                 sample_rate: int = 16000,
                 channels: int = 1,
                 chunk_size: int = 1024,
                 silence_threshold: float = 0.01,
                 silence_duration: float = 1.0):
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_size = chunk_size
        self.silence_threshold = silence_threshold
        self.silence_duration = silence_duration

        self.audio = None
        self.stream = None
        self.is_recording = False
        self.is_listening = False
        self.record_thread = None
        self.listen_thread = None

        self.audio_queue = queue.Queue()
        self.callbacks = []

        # Audio buffer for continuous recording
        self.audio_buffer = []
        self.buffer_lock = threading.Lock()

        # Silence detection
        self.last_sound_time = time.time()
        self.silence_chunks = 0
        self.max_silence_chunks = int(silence_duration * sample_rate / chunk_size)

    def add_callback(self, callback: Callable[[bytes], None]):
        """Add callback for audio chunks"""
        self.callbacks.append(callback)

    def remove_callback(self, callback: Callable[[bytes], None]):
        """Remove callback"""
        if callback in self.callbacks:
            self.callbacks.remove(callback)

    def list_microphones(self) -> List[dict]:
        """List available microphone devices"""
        if not self.audio:
            self.audio = pyaudio.PyAudio()

        devices = []
        for i in range(self.audio.get_device_count()):
            device_info = self.audio.get_device_info_by_index(i)
            if device_info.get('maxInputChannels') > 0:
                devices.append({
                    'index': i,
                    'name': device_info.get('name', 'Unknown'),
                    'channels': device_info.get('maxInputChannels'),
                    'sample_rate': int(device_info.get('defaultSampleRate', 44100))
                })

        return devices

    def _audio_callback(self, in_data, frame_count, time_info, status):
        """PyAudio callback for processing audio chunks"""
        audio_data = np.frombuffer(in_data, dtype=np.int16)

        # Convert to float32 and normalize
        audio_float = audio_data.astype(np.float32) / 32768.0

        # Check for silence
        rms = np.sqrt(np.mean(audio_float**2))
        if rms > self.silence_threshold:
            self.last_sound_time = time.time()
            self.silence_chunks = 0
        else:
            self.silence_chunks += 1

        # Put audio data in queue
        self.audio_queue.put(audio_float.copy())

        # Notify callbacks
        for callback in self.callbacks:
            try:
                callback(in_data)
            except Exception as e:
                logger.error(f"Audio callback error: {e}")

        return (in_data, pyaudio.paContinue)

    def start_listening(self, device_index: Optional[int] = None):
        """Start continuous audio listening"""
        if self.is_listening:
            return

        try:
            self.audio = pyaudio.PyAudio()
            self.stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=self.chunk_size,
                stream_callback=self._audio_callback
            )

            self.is_listening = True
            self.listen_thread = threading.Thread(target=self._listen_loop, daemon=True)
            self.listen_thread.start()

            logger.info(f"Started listening on device {device_index or 'default'}")

        except Exception as e:
            logger.error(f"Failed to start listening: {e}")
            raise

    def stop_listening(self):
        """Stop audio listening"""
        self.is_listening = False

        if self.stream:
            self.stream.stop_stream()
            self.stream.close()

        if self.audio:
            self.audio.terminate()

        logger.info("Stopped listening")

    def _listen_loop(self):
        """Main listening loop"""
        while self.is_listening:
            try:
                # Process audio queue
                while not self.audio_queue.empty() and self.is_listening:
                    audio_chunk = self.audio_queue.get(timeout=0.1)

                    # Add to buffer
                    with self.buffer_lock:
                        self.audio_buffer.append(audio_chunk)

                        # Keep buffer size manageable (last 30 seconds)
                        max_chunks = int(30 * self.sample_rate / self.chunk_size)
                        if len(self.audio_buffer) > max_chunks:
                            self.audio_buffer = self.audio_buffer[-max_chunks:]

            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Listen loop error: {e}")

    def start_recording(self):
        """Start recording audio to buffer"""
        with self.buffer_lock:
            self.audio_buffer = []
        self.is_recording = True
        self.last_sound_time = time.time()
        logger.info("Started recording")

    def stop_recording(self) -> bytes:
        """Stop recording and return audio data as WAV bytes"""
        self.is_recording = False

        with self.buffer_lock:
            if not self.audio_buffer:
                return b''

            # Concatenate all audio chunks
            audio_data = np.concatenate(self.audio_buffer)

            # Convert back to int16
            audio_int16 = (audio_data * 32767).astype(np.int16)

            # Create WAV file in memory
            wav_buffer = io.BytesIO()
            with wave.open(wav_buffer, 'wb') as wav_file:
                wav_file.setnchannels(self.channels)
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(self.sample_rate)
                wav_file.writeframes(audio_int16.tobytes())

            return wav_buffer.getvalue()

    def get_audio_chunk(self, duration_seconds: float = 1.0) -> Optional[bytes]:
        """Get the last N seconds of audio as WAV bytes"""
        with self.buffer_lock:
            if not self.audio_buffer:
                return None

            # Calculate how many chunks we need
            chunks_needed = int(duration_seconds * self.sample_rate / self.chunk_size)
            chunks_needed = min(chunks_needed, len(self.audio_buffer))

            if chunks_needed == 0:
                return None

            # Get the last chunks_needed chunks
            recent_chunks = self.audio_buffer[-chunks_needed:]
            audio_data = np.concatenate(recent_chunks)

            # Convert back to int16
            audio_int16 = (audio_data * 32767).astype(np.int16)

            # Create WAV file in memory
            wav_buffer = io.BytesIO()
            with wave.open(wav_buffer, 'wb') as wav_file:
                wav_file.setnchannels(self.channels)
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(self.sample_rate)
                wav_file.writeframes(audio_int16.tobytes())

            return wav_buffer.getvalue()

    def is_silent(self, duration_seconds: float = 1.0) -> bool:
        """Check if audio has been silent for the specified duration"""
        return self.silence_chunks > (duration_seconds * self.sample_rate / self.chunk_size)

    async def wait_for_speech(self, timeout: float = 10.0) -> bool:
        """Wait for speech to start within timeout"""
        start_time = time.time()
        while time.time() - start_time < timeout:
            if not self.is_silent(0.5):
                return True
            await asyncio.sleep(0.1)
        return False

    def __del__(self):
        """Cleanup resources"""
        self.stop_listening()
