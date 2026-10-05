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
    Trava uma rota para deixar passar só quem tem um dos perfis permitidos.
    Se o perfil não for permitido, a tentativa é registrada em
    `access_denied_log` e a resposta é 403.

    Exemplo:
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
