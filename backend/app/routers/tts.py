"""
Text-to-speech router for converting chatbot responses to audio.
Extends existing chat functionality without modifying response format.
"""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.core.logging import logger
from app.routers.auth import get_current_user
from app.schema.user import UserResponse
from app.services.tts_service import get_tts_service, tts_service

router = APIRouter(
    prefix="/api/v1/tts",
    tags=["Text-to-Speech"],
)


class TTSRequest(BaseModel):
    """Schema for TTS request."""
    text: str = Field(..., min_length=1, max_length=4096)
    voice: Optional[str] = None
    use_elevenlabs: bool = False
    
    class Config:
        """Validation config."""
        json_schema_extra = {
            "example": {
                "text": "Hypertension is a condition where blood pressure consistently exceeds 140/90 mmHg.",
                "voice": "alloy",
                "use_elevenlabs": False
            }
        }


class TTSMetadata(BaseModel):
    """Metadata about TTS generation."""
    format: str
    duration_seconds: Optional[float]
    response_time_ms: float
    model_used: str
    text_length: int


@router.post("/synthesize")
async def synthesize_speech(
    request: TTSRequest,
    current_user: UserResponse = Depends(get_current_user),
) -> StreamingResponse:
    """
    Convert text to speech and return audio stream.
    
    This endpoint extends the chat functionality by allowing
    any text (including chatbot responses) to be converted to audio.
    
    Args:
        request: TTS request with text and options
        current_user: Authenticated user
        
    Returns:
        Audio stream (MP3 format)
    """
    try:
        logger.info(f"TTS request from user {current_user.username}: {len(request.text)} chars")
        
        # Generate speech
        result = await tts_service.synthesize_speech(
            text=request.text,
            use_elevenlabs=request.use_elevenlabs,
            voice=request.voice,
        )
        
        logger.info(
            f"TTS completed for user {current_user.username}: "
            f"{result.response_time_ms}ms, model={result.model_used}"
        )
        
        # Return audio stream
        return StreamingResponse(
            iter([result.audio_data]),
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "attachment; filename=speech.mp3",
                "X-TTS-Model": result.model_used,
                "X-Response-Time-Ms": str(result.response_time_ms),
                "X-Text-Length": str(result.text_length),
            }
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"TTS synthesis failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error synthesizing speech: {str(e)}",
        )


@router.post("/synthesize-metadata", response_model=TTSMetadata)
async def synthesize_speech_with_metadata(
    request: TTSRequest,
    current_user: UserResponse = Depends(get_current_user),
) -> TTSMetadata:
    """
    Convert text to speech and return metadata only (no audio).
    
    Useful for checking TTS parameters before downloading audio.
    
    Args:
        request: TTS request with text and options
        current_user: Authenticated user
        
    Returns:
        TTS metadata without audio data
    """
    try:
        # Generate speech
        result = await tts_service.synthesize_speech(
            text=request.text,
            use_elevenlabs=request.use_elevenlabs,
            voice=request.voice,
        )
        
        return TTSMetadata(
            format=result.format,
            duration_seconds=result.duration_seconds,
            response_time_ms=result.response_time_ms,
            model_used=result.model_used,
            text_length=result.text_length,
        )
    except Exception as e:
        logger.error(f"TTS metadata generation failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating TTS metadata: {str(e)}",
        )
