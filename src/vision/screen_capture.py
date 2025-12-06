"""
Screen capture functionality for extracting presentation content
"""

import time
import threading
import asyncio
from typing import Optional, Tuple, Callable
from concurrent.futures import ThreadPoolExecutor
import cv2
import numpy as np
import mss
from PIL import Image
import logging

logger = logging.getLogger(__name__)


class ScreenCapture:
    """Handles real-time screen capture for presentation analysis"""

    def __init__(self, fps: int = 2, monitor: int = 1):
        self.fps = fps
        self.monitor = monitor
        self.capture_interval = 1.0 / fps
        self.is_capturing = False
        self.sct = mss.mss()
        self.monitor_info = self.sct.monitors[monitor]
        self.current_frame: Optional[np.ndarray] = None
        self.executor = ThreadPoolExecutor(max_workers=2)
        self.capture_thread: Optional[threading.Thread] = None
        self.callbacks = []

    def add_callback(self, callback: Callable[[np.ndarray], None]):
        """Add callback function to receive captured frames"""
        self.callbacks.append(callback)

    def remove_callback(self, callback: Callable[[np.ndarray], None]):
        """Remove callback function"""
        if callback in self.callbacks:
            self.callbacks.remove(callback)

    def _capture_loop(self):
        """Main capture loop running in separate thread"""
        logger.info(f"Starting screen capture at {self.fps} FPS")

        # Initialize mss in the capture thread to avoid threading issues
        try:
            local_sct = mss.mss()
            local_monitor_info = local_sct.monitors[self.monitor]
        except Exception as e:
            logger.error(f"Failed to initialize screen capture in thread: {e}")
            self.is_capturing = False
            return

        while self.is_capturing:
            start_time = time.time()

            try:
                # Capture screen using thread-local mss instance
                screenshot = local_sct.grab(local_monitor_info)

                # Convert to numpy array
                frame = np.frombuffer(screenshot.bgra, dtype=np.uint8)
                frame = frame.reshape((screenshot.height, screenshot.width, 4))

                # Convert BGRA to BGR
                frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

                # Store current frame
                self.current_frame = frame.copy()

                # Notify callbacks
                for callback in self.callbacks:
                    try:
                        callback(frame.copy())
                    except Exception as e:
                        logger.error(f"Callback error: {e}")

            except Exception as e:
                logger.error(f"Screen capture error: {e}")
                # If we get threading errors, try to reinitialize
                if "thread" in str(e).lower() or "local" in str(e).lower():
                    try:
                        local_sct = mss.mss()
                        local_monitor_info = local_sct.monitors[self.monitor]
                        logger.info("Reinitialized screen capture after threading error")
                    except Exception as reinit_error:
                        logger.error(f"Failed to reinitialize screen capture: {reinit_error}")
                        self.is_capturing = False
                        break

            # Maintain frame rate
            elapsed = time.time() - start_time
            sleep_time = max(0, self.capture_interval - elapsed)
            time.sleep(sleep_time)

        logger.info("Screen capture stopped")

    def start_capture(self):
        """Start screen capture in background thread"""
        if self.is_capturing:
            return

        self.is_capturing = True
        self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.capture_thread.start()

    def stop_capture(self):
        """Stop screen capture"""
        self.is_capturing = False
        if self.capture_thread:
            self.capture_thread.join(timeout=1.0)

    def get_current_frame(self) -> Optional[np.ndarray]:
        """Get the most recent captured frame"""
        return self.current_frame.copy() if self.current_frame is not None else None

    def get_monitor_info(self) -> dict:
        """Get information about the capture monitor"""
        return {
            "width": self.monitor_info["width"],
            "height": self.monitor_info["height"],
            "left": self.monitor_info["left"],
            "top": self.monitor_info["top"]
        }

    async def capture_frame_async(self) -> Optional[np.ndarray]:
        """Async version to get current frame"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, self.get_current_frame)

    def __del__(self):
        """Cleanup resources"""
        self.stop_capture()
        self.executor.shutdown(wait=False)
