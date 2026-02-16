"""
Lightweight AI service skeleton.
Provides placeholder implementations for text generation, TTS, and image analysis.
These are additive and safe — replace with real LLM/TTS/image code later.
"""
from typing import Optional
import base64
import time

from app.core.logging import logger


class AIService:
    """Minimal AI service used as a safe placeholder.

    Replace internals with real LLM/TTS/image pipelines as needed.
    """

    def __init__(self) -> None:
        self._initialized = False

    async def initialize(self) -> None:
        """No-op initialization to match RAG service pattern."""
        logger.info("AIService: initialize (placeholder)")
        # Simulate light init delay
        time.sleep(0.01)
        self._initialized = True

    def generate_text(self, prompt: str) -> str:
        """Return a deterministic echo for now.

        Replace with real LLM inference or API call.
        """
        logger.debug(f"AIService.generate_text called with prompt len={len(prompt)}")
        return f"[ai-placeholder] {prompt}"

    def tts_synthesize(self, text: str) -> dict:
        """Return a tiny base64-encoded WAV placeholder payload metadata.

        This avoids adding heavy TTS dependencies; clients should treat this
        as a placeholder until a real TTS backend is wired.
        """
        logger.debug(f"AIService.tts_synthesize called, len(text)={len(text)}")
        # Small silent WAV header base64 (placeholder) or empty payload
        payload_b64 = base64.b64encode(b"SILENCE").decode("ascii")
        return {"filename": "tts_placeholder.wav", "content_type": "audio/wav", "data_base64": payload_b64}

    def analyze_image(self, image_bytes: bytes) -> dict:
        """Return simple metadata about the provided image bytes.

        Replace with CV model inference in a later iteration.
        """
        logger.debug(f"AIService.analyze_image called, bytes={len(image_bytes)}")
        return {"analysis": "placeholder", "size_bytes": len(image_bytes)}


# Export a singleton for simple import/use in routers
ai_service = AIService()
