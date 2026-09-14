from datetime import timedelta

from sqlalchemy.orm import Session

from app.core import security
from app.models import User


class IdentityUserAlreadyExistsError(Exception):
    """Raised when registration uses an email already owned by a user."""


class IdentityApplication:
    """Application logic owned by the standalone Identity service."""

    def __init__(self, db: Session):
        self.db = db

    def find_user_by_email(self, email: str) -> User | None:
        return self.db.query(User).filter(User.email == email).first()

    def find_user_by_id(self, user_id: str) -> User | None:
        return self.db.query(User).filter(User.id == user_id).first()

    def register_user(self, email: str, password: str) -> User:
        if self.find_user_by_email(email):
            raise IdentityUserAlreadyExistsError(
                "The user with this email already exists in the system."
            )

        user = User(
            email=email,
            hashed_password=security.get_password_hash(password),
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def authenticate_user(self, email: str, password: str) -> User | None:
        user = self.find_user_by_email(email)
        if not user or not security.verify_password(password, user.hashed_password):
            return None
        return user

    def create_access_token(
        self, user_id: str, expires_delta: timedelta | None = None
    ) -> str:
        return security.create_access_token({"sub": user_id}, expires_delta)
