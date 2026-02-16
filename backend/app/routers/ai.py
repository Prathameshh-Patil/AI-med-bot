"""
AI router with lightweight placeholder endpoints for text generation, TTS, and image analysis.
These endpoints are intentionally minimal and non-blocking; replace implementations
in `app.services.ai_service` with real integrations when ready.
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel

from app.core.logging import logger
from app.services.ai_service import ai_service


router = APIRouter(prefix="/api/v1/ai", tags=["ai"])


class TextPrompt(BaseModel):
    prompt: str


@router.post("/generate")
async def generate_text(payload: TextPrompt):
    """Generate text for a prompt (placeholder)."""
    if not payload.prompt:
        raise HTTPException(status_code=400, detail="Prompt is required")
    result = ai_service.generate_text(payload.prompt)
    return {"text": result}


class TTSRequest(BaseModel):
    text: str


@router.post("/tts")
async def synthesize_tts(payload: TTSRequest):
    """Synthesize text to speech (placeholder returning base64 data)."""
    if not payload.text:
        raise HTTPException(status_code=400, detail="Text is required")
    res = ai_service.tts_synthesize(payload.text)
    return res


@router.post("/analyze-image")
async def analyze_image(file: UploadFile = File(...)):
    """Analyze an uploaded image (placeholder)."""
    content = await file.read()
    logger.info(f"Received image for analysis: filename={file.filename}, size={len(content)}")
    analysis = ai_service.analyze_image(content)
    return {"filename": file.filename, "analysis": analysis}
