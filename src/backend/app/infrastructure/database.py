import os
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

# backend/app/infrastructure/database.py -> parents[3] == src/
_DEFAULT_DB_PATH = Path(__file__).resolve().parents[3] / "database" / "investicore.db"


def get_database_url() -> str:
    return os.getenv("INVESTICORE_DATABASE_URL", f"sqlite:///{_DEFAULT_DB_PATH}")


def create_db_engine(url: str | None = None) -> Engine:
    engine = create_engine(url or get_database_url())

    if engine.dialect.name == "sqlite":
        # O SQLite ignora chaves estrangeiras por padrão; sem isto o vínculo
        # N:N poderia apontar para dossiês/entidades inexistentes.
        @event.listens_for(engine, "connect")
        def _enable_foreign_keys(dbapi_connection, _):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False)


def init_db(engine: Engine) -> None:
    """Cria as tabelas ausentes. Chamar na inicialização do servidor."""
    from app.infrastructure.models import Base

    if engine.dialect.name == "sqlite" and engine.url.database:
        Path(engine.url.database).parent.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(engine)


@contextmanager
def session_scope(factory: sessionmaker[Session]) -> Iterator[Session]:
    """Unidade de trabalho: commit ao sair sem erro, rollback caso contrário."""
    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
