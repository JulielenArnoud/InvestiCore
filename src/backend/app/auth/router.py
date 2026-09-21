from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from app.auth.schemas import LoginRequest, TokenResponse, UserOut
from app.auth.service import authenticate_user
from app.core.security import create_access_token
from app.db import get_session

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, session: Session = Depends(get_session)):
    user = authenticate_user(session, payload.email, payload.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha inválidos.",
        )

    token = create_access_token(subject=user.email, role=user.role.value)
    return TokenResponse(
        access_token=token,
        user=UserOut(name=user.name, email=user.email, role=user.role),
    )
