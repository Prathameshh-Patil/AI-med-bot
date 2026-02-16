"""
Router to record and retrieve patient conversation history.
Additive endpoints for storing/retrieving messages linked to a user ID.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.patient_history import PatientHistory
from app.core.logging import logger


router = APIRouter(prefix="/api/v1/history", tags=["history"])


class HistoryCreate(BaseModel):
    user_id: int
    role: str
    content: str


class HistoryOut(BaseModel):
    id: int
    user_id: int
    role: str
    content: str

    class Config:
        orm_mode = True


@router.post("/", response_model=HistoryOut)
def create_history(payload: HistoryCreate, db: Session = Depends(get_db)):
    if not payload.content:
        raise HTTPException(status_code=400, detail="Content required")

    obj = PatientHistory(user_id=payload.user_id, role=payload.role, content=payload.content)
    db.add(obj)
    db.commit()
    db.refresh(obj)

    logger.info(f"Created history entry for user {payload.user_id}")
    return obj


@router.get("/user/{user_id}", response_model=List[HistoryOut])
def get_history_for_user(user_id: int, limit: int = 50, db: Session = Depends(get_db)):
    entries = (
        db.query(PatientHistory)
        .filter(PatientHistory.user_id == user_id)
        .order_by(PatientHistory.created_at.desc())
        .limit(limit)
        .all()
    )
    return list(reversed(entries))
