from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.domain.roles import Role
from app.infrastructure.database.models.user_model import UserModel
from app.infrastructure.repositories.sqlalchemy_access_denied_log_repository import (
    AccessDeniedLogRepository,
)
from app.infrastructure.database.session import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> UserModel:
    try:
        payload = decode_access_token(token)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciais inválidas ou sessão expirada.",
        )

    email = payload.get("sub")
    user = db.execute(
        select(UserModel).where(UserModel.email == email)
    ).scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário não encontrado.",
        )
    return user


def require_role(*allowed_roles: Role):
    """
    Locks a route so that only users with one of the allowed roles can pass.
    If the role is not allowed, the attempt is recorded in
    `access_denied_log` and the response is 403.

    Example:
        @router.get("/atribuir-tarefas")
        def endpoint(user: UserModel = Depends(require_role(Role.HEAD_OF_INVESTIGATION))):
            ...
    """

    def _checker(
        request: Request,
        user: UserModel = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> UserModel:
        if user.role not in allowed_roles:
            AccessDeniedLogRepository(db).append(
                user=user,
                method=request.method,
                path=request.url.path,
                required_roles=[role.value for role in allowed_roles],
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Seu perfil não tem permissão para acessar este recurso.",
            )
        return user

    return _checker
