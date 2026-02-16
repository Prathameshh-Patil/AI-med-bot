"""
Speech-to-text service using OpenAI Whisper or Groq Whisper.
Converts audio to text for voice query support.
"""
import time
from typing import Optional

import httpx
from pydantic import BaseModel

from app.core.config import get_settings
from app.core.logging import logger


class TranscriptionResult(BaseModel):
    """Structured transcription result."""
    text: str
    language: Optional[str] = None
    duration_seconds: Optional[float] = None
    response_time_ms: float
    model_used: str


class SpeechToTextService:
    """Service for speech-to-text conversion."""
    
    def __init__(self):
        """Initialize speech-to-text service."""
        self.settings = get_settings()
        self.groq_api_key = self.settings.GROQ_API_KEY if hasattr(self.settings, 'GROQ_API_KEY') else None
        self.openai_api_key = self.settings.OPENAI_API_KEY if hasattr(self.settings, 'OPENAI_API_KEY') else None
        self.timeout = self.settings.LLM_TIMEOUT if hasattr(self.settings, 'LLM_TIMEOUT') else 30.0
        
        logger.info("Speech-to-text service initialized")
    
    async def transcribe_audio(
        self,
        audio_data: bytes,
        filename: str,
        use_groq: bool = True,
    ) -> TranscriptionResult:
        """
        Transcribe audio to text using Whisper.
        
        Args:
            audio_data: Audio file bytes
            filename: Original filename (for content type detection)
            use_groq: Use Groq Whisper if True, else OpenAI
            
        Returns:
            Structured transcription result
        """
        start_time = time.time()
        
        try:
            # Call appropriate API
            if use_groq and self.groq_api_key:
                result = await self._call_groq_whisper(audio_data, filename)
            elif self.openai_api_key:
                result = await self._call_openai_whisper(audio_data, filename)
            else:
                raise ValueError("No speech-to-text API key configured")
            
            elapsed = (time.time() - start_time) * 1000
            
            return TranscriptionResult(
                text=result["text"],
                language=result.get("language"),
                duration_seconds=result.get("duration"),
                response_time_ms=round(elapsed, 2),
                model_used=result["model"],
            )
        except Exception as e:
            logger.error(f"Transcription failed: {str(e)}")
            elapsed = (time.time() - start_time) * 1000
            
            # Fallback response
            return TranscriptionResult(
                text="",
                language=None,
                duration_seconds=None,
                response_time_ms=round(elapsed, 2),
                model_used="fallback",
            )
    
    async def _call_groq_whisper(self, audio_data: bytes, filename: str) -> dict:
        """Call Groq Whisper API."""
        url = "https://api.groq.com/openai/v1/audio/transcriptions"
        headers = {
            "Authorization": f"Bearer {self.groq_api_key}",
        }
        
        # Prepare multipart form data
        files = {
            "file": (filename, audio_data, "audio/mpeg"),
        }
        data = {
            "model": "whisper-large-v3-turbo",
            "response_format": "json",
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, headers=headers, files=files, data=data)
            response.raise_for_status()
            result = response.json()
            
            return {
                "text": result["text"],
                "language": result.get("language"),
                "duration": result.get("duration"),
                "model": "whisper-large-v3-turbo",
            }
    
    async def _call_openai_whisper(self, audio_data: bytes, filename: str) -> dict:
        """Call OpenAI Whisper API."""
        url = "https://api.openai.com/v1/audio/transcriptions"
        headers = {
            "Authorization": f"Bearer {self.openai_api_key}",
        }
        
        # Prepare multipart form data
        files = {
            "file": (filename, audio_data, "audio/mpeg"),
        }
        data = {
            "model": "whisper-1",
            "response_format": "json",
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, headers=headers, files=files, data=data)
            response.raise_for_status()
            result = response.json()
            
            return {
                "text": result["text"],
                "language": result.get("language"),
                "duration": result.get("duration"),
                "model": "whisper-1",
            }


# Global speech-to-text service instance
speech_service = SpeechToTextService()


async def get_speech_service() -> SpeechToTextService:
    """
    Dependency injection function for speech-to-text service.
    
    Returns:
        Speech-to-text service instance
    """
    return speech_service
