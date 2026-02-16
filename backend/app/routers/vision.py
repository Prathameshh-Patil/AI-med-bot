"""
Vision router for medical image analysis.
Provides skin disease detection from uploaded images.
"""
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.logging import logger
from app.db.session import get_db
from app.models.image_analysis import ImageAnalysis
from app.routers.auth import get_current_user
from app.schema.user import UserResponse
from app.services.vision_service import VisionAnalysisResult, get_vision_service, vision_service

router = APIRouter(
    prefix="/api/v1/vision",
    tags=["Vision"],
)


@router.post("/analyze", response_model=VisionAnalysisResult)
async def analyze_image(
    file: UploadFile = File(...),
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> VisionAnalysisResult:
    """
    Analyze medical image for skin conditions.
    
    Accepts image upload and returns probable condition with explanation.
    Stores analysis metadata linked to authenticated user.
    
    Args:
        file: Uploaded image file
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Vision analysis result with condition, confidence, and disclaimer
    """
    try:
        # Validate file type
        if not file.content_type or not file.content_type.startswith('image/'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File must be an image (JPEG, PNG, etc.)",
            )
        
        # Read image data
        image_data = await file.read()
        
        # Validate file size (max 10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        if len(image_data) > max_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Image size must be less than 10MB",
            )
        
        logger.info(f"Analyzing image for user {current_user.username}: {file.filename}")
        
        # Analyze image
        result = await vision_service.analyze_image(image_data)
        
        # Store metadata in database
        analysis_record = ImageAnalysis(
            user_id=current_user.id,
            probable_condition=result.probable_condition,
            confidence=result.confidence,
            explanation=result.explanation,
            model_used=result.model_used,
            image_filename=file.filename,
            image_size_bytes=len(image_data),
        )
        db.add(analysis_record)
        db.commit()
        
        logger.info(f"Image analysis completed for user {current_user.username}: {result.probable_condition}")
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Image analysis failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error analyzing image: {str(e)}",
        )
