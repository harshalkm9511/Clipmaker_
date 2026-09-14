from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api import deps
from app.models import User
from app.schemas import UserCreate, UserResponse, Token
from app.services.identity_client import IdentityClient, IdentityClientError

router = APIRouter()

@router.post("/register", response_model=UserResponse)
def register(
    *,
    db: Session = Depends(deps.get_db),
    user_in: UserCreate,
) -> Any:
    """
    Create new user.
    """
    try:
        user = IdentityClient().register_user(user_in.email, user_in.password)
    except IdentityClientError as error:
        raise HTTPException(
            status_code=error.status_code, detail=error.detail
        ) from error
    return user

@router.post("/login", response_model=Token)
def login_access_token(
    db: Session = Depends(deps.get_db), form_data: OAuth2PasswordRequestForm = Depends()
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    try:
        return IdentityClient().login(form_data.username, form_data.password)
    except IdentityClientError as error:
        raise HTTPException(
            status_code=error.status_code, detail=error.detail
        ) from error

@router.get("/me", response_model=UserResponse)
def read_current_user(
    current_user: User = Depends(deps.get_current_user)
) -> Any:
    """
    Get current user.
    """
    return current_user
