import os
from datetime import datetime, timedelta
from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db

from .service import IdentityApplication, IdentityUserAlreadyExistsError


app = FastAPI(title="Identity API")


class RegisterInput(BaseModel):
    email: str
    password: str


class LoginInput(BaseModel):
    email: str
    password: str


class UserOutput(BaseModel):
    id: str
    email: str
    created_at: datetime


class TokenOutput(BaseModel):
    access_token: str
    token_type: str


def require_internal_caller(
    x_internal_caller: Optional[str] = Header(default=None),
) -> str:
    expected = os.environ.get("IDENTITY_INTERNAL_CALLER", "backend")
    if x_internal_caller != expected:
        raise HTTPException(status_code=401, detail="Missing internal caller identity")
    return x_internal_caller


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post(
    "/internal/register",
    response_model=UserOutput,
    dependencies=[Depends(require_internal_caller)],
)
def register(payload: RegisterInput, db: Session = Depends(get_db)):
    try:
        return IdentityApplication(db).register_user(payload.email, payload.password)
    except IdentityUserAlreadyExistsError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post(
    "/internal/login",
    response_model=TokenOutput,
    dependencies=[Depends(require_internal_caller)],
)
def login(payload: LoginInput, db: Session = Depends(get_db)):
    identity = IdentityApplication(db)
    user = identity.authenticate_user(payload.email, payload.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return {
        "access_token": identity.create_access_token(user.id, expires),
        "token_type": "bearer",
    }


@app.get(
    "/internal/users/{user_id}",
    response_model=UserOutput,
    dependencies=[Depends(require_internal_caller)],
)
def get_user(user_id: str, db: Session = Depends(get_db)):
    user = IdentityApplication(db).find_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
