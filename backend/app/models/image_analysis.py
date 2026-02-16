"""
Image analysis database model.
"""
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text, func

from app.db.session import Base


class ImageAnalysis(Base):
    """Model for storing image analysis metadata."""
    
    __tablename__ = "image_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Analysis results
    probable_condition = Column(String(500), nullable=False)
    confidence = Column(Float, nullable=False)
    explanation = Column(Text, nullable=False)
    model_used = Column(String(100), nullable=False)
    
    # Image metadata
    image_filename = Column(String(255), nullable=True)
    image_size_bytes = Column(Integer, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self) -> str:
        """String representation."""
        return f"<ImageAnalysis(id={self.id}, user_id={self.user_id}, condition={self.probable_condition})>"
