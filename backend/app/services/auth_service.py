"""
Authentication service with user management and JWT operations.
Implements business logic for user registration, login, and token management.
"""
from typing import Optional

from sqlalchemy.orm import Session

from app.core.logging import logger
from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.schema.user import Token, UserCreate


class AuthService:
    """Service for authentication operations."""

    @staticmethod
    def create_user(db: Session, user_create: UserCreate) -> User:
        """Create a new user in the database."""
        existing_user = db.query(User).filter(
            (User.username == user_create.username) | (User.email == user_create.email)
        ).first()

        if existing_user:
            logger.warning(f"Attempt to create duplicate user: {user_create.username}")
            raise ValueError("Username or email already registered")

        # Log byte length of incoming password to diagnose bcrypt 72-byte errors
        try:
            pw_bytes_len = len(user_create.password.encode('utf-8')) if user_create.password is not None else 0
        except Exception:
            pw_bytes_len = None
        logger.info(f"Creating user {user_create.username}: password byte length={pw_bytes_len}")
        hashed_password = hash_password(user_create.password)
        db_user = User(
            username=user_create.username,
            email=user_create.email,
            hashed_password=hashed_password,
            full_name=user_create.full_name,
        )

        db.add(db_user)
        db.commit()
        db.refresh(db_user)

        logger.info(f"User created successfully: {user_create.username}")
        return db_user

    @staticmethod
    def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
        """Authenticate user by username and password."""
        user = db.query(User).filter(User.username == username).first()

        if not user:
            logger.warning(f"Login attempt with non-existent user: {username}")
            return None

        if not verify_password(password, user.hashed_password):
            logger.warning(f"Failed login attempt for user: {username}")
            return None

        logger.info(f"User authenticated successfully: {username}")
        return user

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        """Get user by ID."""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_user_by_username(db: Session, username: str) -> Optional[User]:
        """Get user by username."""
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def generate_tokens(user: User) -> Token:
        """Generate access and refresh tokens for user."""
        access_token = create_access_token(
            data={"sub": user.username, "user_id": user.id}
        )
        refresh_token = create_refresh_token(
            data={"sub": user.username, "user_id": user.id}
        )

        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
        )

    @staticmethod
    def deactivate_user(db: Session, user_id: int) -> bool:
        """Deactivate a user account."""
        user = db.query(User).filter(User.id == user_id).first()

        if not user:
            return False

        user.is_active = False
        db.commit()

        logger.info(f"User deactivated: {user_id}")
        return True
