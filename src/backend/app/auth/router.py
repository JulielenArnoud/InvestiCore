import math

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.auth.schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserOut,
)
from app.auth.dependencies import get_current_user
from app.auth.login_rate_limiter import LoginRateLimiter, get_login_rate_limiter
from app.auth.service import authenticate_user, register_client
from app.core.security import create_access_token
from app.infrastructure.database.models.user_model import UserModel
from app.infrastructure.database.session import get_db

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
)
def register(
    payload: RegisterRequest,
    session: Session = Depends(get_db),
):
    user = register_client(
        session=session,
        name=payload.name,
        email=str(payload.email),
        password=payload.password,
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe uma conta cadastrada com este e-mail.",
        )

    return UserOut(
        id=user.id,
        name=user.name,
        email=user.email,
        role=user.role,
    )


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    request: Request,
    session: Session = Depends(get_db),
    rate_limiter: LoginRateLimiter = Depends(get_login_rate_limiter),
):
    client_ip = request.client.host if request.client else "unknown"
    attempt_key = rate_limiter.key_for(client_ip, str(payload.email))
    retry_after = rate_limiter.retry_after(attempt_key)
    if retry_after:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=(
                "Muitas tentativas de login sem sucesso. "
                f"Tente novamente em {math.ceil(retry_after / 60)} minuto(s)."
            ),
            headers={"Retry-After": str(retry_after)},
        )

    user = authenticate_user(
        session,
        str(payload.email),
        payload.password,
    )

    if not user:
        rate_limiter.register_failure(attempt_key)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha inválidos.",
        )

    rate_limiter.reset(attempt_key)
    token = create_access_token(
        subject=user.email,
        role=user.role.value,
    )

    return TokenResponse(
        access_token=token,
        user=UserOut(
            id=user.id,
            name=user.name,
            email=user.email,
            role=user.role,
        ),
    )


@router.get("/me", response_model=UserOut)
def read_current_user(user: UserModel = Depends(get_current_user)):
    return UserOut(
        id=user.id,
        name=user.name,
        email=user.email,
        role=user.role,
    )
