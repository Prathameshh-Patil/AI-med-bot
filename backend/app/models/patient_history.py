"""
PatientHistory model to store user conversation history and notes.
Additive-only model used to record chat transcripts or assistant responses.
"""
from sqlalchemy import Column, Integer, DateTime, String, Text, func

from app.db.session import Base


class PatientHistory(Base):
    """Store conversational history or notes for a user."""

    __tablename__ = "patient_histories"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    role = Column(String(32), nullable=False, default="assistant")
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self) -> str:
        return f"<PatientHistory(id={self.id}, user_id={self.user_id}, role={self.role})>"
