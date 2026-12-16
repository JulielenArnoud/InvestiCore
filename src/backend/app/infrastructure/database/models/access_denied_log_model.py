from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, String, event
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


def _utcnow() -> datetime:
    return datetime.now(UTC)


class AccessDeniedLogModel(Base):
    """Record of access attempts blocked by role (RNF-SEG-02).

    Insert-only table: updating or deleting a row via the ORM raises an error.
    """

    __tablename__ = "access_denied_log"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    user_email: Mapped[str] = mapped_column(String(255))
    user_role: Mapped[str] = mapped_column(String(40))
    method: Mapped[str] = mapped_column(String(10))
    path: Mapped[str] = mapped_column(String(500))
    required_roles: Mapped[str] = mapped_column(String(255))
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow
    )


# Estes eventos só barram alterações feitas pela unit of work do ORM; UPDATE/DELETE
# em massa (query.update/delete) ou SQL direto não passam por eles.
@event.listens_for(AccessDeniedLogModel, "before_update")
def _block_update(_mapper, _connection, _target):
    raise RuntimeError("O log de acessos negados é imutável: não pode ser alterado.")


@event.listens_for(AccessDeniedLogModel, "before_delete")
def _block_delete(_mapper, _connection, _target):
    raise RuntimeError("O log de acessos negados é imutável: não pode ser apagado.")
