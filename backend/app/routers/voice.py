"""
Voice router for speech-to-text and voice queries.
Converts audio to text and forwards to chat pipeline.
"""
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from pydantic import BaseModel

from app.core.logging import logger
from app.routers.auth import get_current_user
from app.routers.chat import ChatQuery, ChatResponse, chat_query
from app.schema.user import UserResponse
from app.services.speech_service import TranscriptionResult, get_speech_service, speech_service

router = APIRouter(
    prefix="/api/v1/voice",
    tags=["Voice"],
)


class VoiceQueryResponse(BaseModel):
    """Response for voice query with transcription and chat response."""
    transcription: TranscriptionResult
    chat_response: ChatResponse


@router.post("/transcribe", response_model=TranscriptionResult)
async def transcribe_audio(
    file: UploadFile = File(...),
    current_user: UserResponse = Depends(get_current_user),
) -> TranscriptionResult:
    """
    Transcribe audio file to text using Whisper.
    
    Args:
        file: Audio file (mp3, wav, m4a, etc.)
        current_user: Authenticated user
        
    Returns:
        Transcription result with text and metadata
    """
    try:
        # Validate file type
        allowed_types = ['audio/', 'video/']  # Whisper accepts video files too
        if not file.content_type or not any(file.content_type.startswith(t) for t in allowed_types):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File must be an audio file (mp3, wav, m4a, etc.)",
            )
        
        # Read audio data
        audio_data = await file.read()
        
        # Validate file size (max 25MB for Whisper)
        max_size = 25 * 1024 * 1024  # 25MB
        if len(audio_data) > max_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Audio file size must be less than 25MB",
            )
        
        logger.info(f"Transcribing audio for user {current_user.username}: {file.filename}")
        
        # Transcribe audio
        result = await speech_service.transcribe_audio(audio_data, file.filename)
        
        if not result.text:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to transcribe audio. Please try again.",
            )
        
        logger.info(f"Transcription completed for user {current_user.username}: {len(result.text)} chars")
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Transcription failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error transcribing audio: {str(e)}",
        )


@router.post("/input", response_model=VoiceQueryResponse)
async def voice_query(
    file: UploadFile = File(...),
    current_user: UserResponse = Depends(get_current_user),
) -> VoiceQueryResponse:
    """
    Voice query: transcribe audio and forward to chat pipeline.
    
    This endpoint combines speech-to-text with the existing chat pipeline:
    1. Transcribe audio to text
    2. Forward transcript to chat query endpoint
    3. Return both transcription and chat response
    
    Args:
        file: Audio file with voice query
        current_user: Authenticated user
        
    Returns:
        Combined response with transcription and chat answer
    """
    try:
        # Step 1: Transcribe audio
        transcription = await transcribe_audio(file, current_user)
        
        if not transcription.text:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Could not transcribe audio. Please try again.",
            )
        
        logger.info(f"Voice query from user {current_user.username}: {transcription.text}")
        
        # Step 2: Forward to chat pipeline
        chat_request = ChatQuery(query=transcription.text)
        chat_response = await chat_query(chat_request)
        
        return VoiceQueryResponse(
            transcription=transcription,
            chat_response=chat_response,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Voice query failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing voice query: {str(e)}",
        )
