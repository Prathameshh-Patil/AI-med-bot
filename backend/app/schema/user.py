"""
Pydantic schemas for request/response validation.
Provides type safety and automatic documentation.
"""
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    """Base user schema with common fields."""
    
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = Field(None, max_length=100)


class UserCreate(UserBase):
    """Schema for user creation with password."""
    
    password: str = Field(..., min_length=8, max_length=100)


class UserUpdate(BaseModel):
    """Schema for user updates."""
    
    full_name: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None


class UserResponse(UserBase):
    """Schema for returning user data."""
    
    id: int
    is_active: bool
    
    class Config:
        """Pydantic config for ORM compatibility."""
        from_attributes = True


class UserLogin(BaseModel):
    """Schema for user login request."""
    
    username: str
    password: str


class Token(BaseModel):
    """Schema for JWT token response."""
    
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema for token payload data."""
    
    username: Optional[str] = None
    user_id: Optional[int] = None
