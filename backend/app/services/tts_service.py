"""
Text-to-speech service using OpenAI TTS or ElevenLabs.
Converts chatbot responses to audio.
"""
import time
from typing import Optional

import httpx
from pydantic import BaseModel

from app.core.config import get_settings
from app.core.logging import logger


class TTSResult(BaseModel):
    """Structured TTS result."""
    audio_data: bytes
    format: str = "mp3"
    duration_seconds: Optional[float] = None
    response_time_ms: float
    model_used: str
    text_length: int


class TextToSpeechService:
    """Service for text-to-speech conversion."""
    
    def __init__(self):
        """Initialize TTS service."""
        self.settings = get_settings()
        self.openai_api_key = self.settings.OPENAI_API_KEY if hasattr(self.settings, 'OPENAI_API_KEY') else None
        self.elevenlabs_api_key = self.settings.ELEVENLABS_API_KEY if hasattr(self.settings, 'ELEVENLABS_API_KEY') else None
        self.timeout = self.settings.LLM_TIMEOUT if hasattr(self.settings, 'LLM_TIMEOUT') else 30.0
        
        logger.info("Text-to-speech service initialized")
    
    async def synthesize_speech(
        self,
        text: str,
        use_elevenlabs: bool = False,
        voice: Optional[str] = None,
    ) -> TTSResult:
        """
        Convert text to speech.
        
        Args:
            text: Text to convert to speech
            use_elevenlabs: Use ElevenLabs if True, else OpenAI
            voice: Voice ID/name (optional)
            
        Returns:
            Structured TTS result with audio data
        """
        start_time = time.time()
        
        try:
            # Truncate text if too long (max 4096 chars for OpenAI)
            max_length = 4096
            if len(text) > max_length:
                text = text[:max_length] + "..."
                logger.warning(f"Text truncated to {max_length} characters for TTS")
            
            # Call appropriate API
            if use_elevenlabs and self.elevenlabs_api_key:
                result = await self._call_elevenlabs(text, voice)
            elif self.openai_api_key:
                result = await self._call_openai_tts(text, voice)
            else:
                raise ValueError("No TTS API key configured")
            
            elapsed = (time.time() - start_time) * 1000
            
            return TTSResult(
                audio_data=result["audio_data"],
                format=result.get("format", "mp3"),
                duration_seconds=result.get("duration"),
                response_time_ms=round(elapsed, 2),
                model_used=result["model"],
                text_length=len(text),
            )
        except Exception as e:
            logger.error(f"TTS synthesis failed: {str(e)}")
            raise
    
    async def _call_openai_tts(self, text: str, voice: Optional[str] = None) -> dict:
        """Call OpenAI TTS API."""
        url = "https://api.openai.com/v1/audio/speech"
        headers = {
            "Authorization": f"Bearer {self.openai_api_key}",
            "Content-Type": "application/json",
        }
        
        # Available voices: alloy, echo, fable, onyx, nova, shimmer
        voice = voice or "alloy"
        
        payload = {
            "model": "tts-1",
            "input": text,
            "voice": voice,
            "response_format": "mp3",
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            
            return {
                "audio_data": response.content,
                "format": "mp3",
                "model": "tts-1",
            }
    
    async def _call_elevenlabs(self, text: str, voice_id: Optional[str] = None) -> dict:
        """Call ElevenLabs TTS API."""
        # Default voice ID (Rachel)
        voice_id = voice_id or "21m00Tcm4TlvDq8ikWAM"
        
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        headers = {
            "xi-api-key": self.elevenlabs_api_key,
            "Content-Type": "application/json",
        }
        
        payload = {
            "text": text,
            "model_id": "eleven_monolingual_v1",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75,
            }
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            
            return {
                "audio_data": response.content,
                "format": "mp3",
                "model": "eleven_monolingual_v1",
            }


# Global TTS service instance
tts_service = TextToSpeechService()


async def get_tts_service() -> TextToSpeechService:
    """
    Dependency injection function for TTS service.
    
    Returns:
        TTS service instance
    """
    return tts_service
