from sqlalchemy import select
from sqlalchemy.orm import Session

from app.infrastructure.database.models.access_denied_log_model import (
    AccessDeniedLogModel,
)
from app.infrastructure.database.models.user_model import UserModel


class AccessDeniedLogRepository:
    """Only exposes append and reads. There is no update or delete on purpose."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def append(
        self,
        *,
        user: UserModel,
        method: str,
        path: str,
        required_roles: list[str],
    ) -> None:
        self._db.add(
            AccessDeniedLogModel(
                user_id=user.id,
                user_email=user.email,
                user_role=user.role.value,
                method=method,
                path=path,
                required_roles=", ".join(required_roles),
            )
        )
        # Commit imediato: o registro precisa ficar gravado mesmo com a requisição
        # terminando em 403 logo em seguida.
        self._db.commit()

    def list_all(self) -> list[AccessDeniedLogModel]:
        return list(
            self._db.execute(
                select(AccessDeniedLogModel).order_by(AccessDeniedLogModel.id)
            ).scalars()
        )
