import os
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker


_DEFAULT_DB_PATH = (
    Path(__file__).resolve().parents[4] / "database" / "investicore.db"
)


def get_database_url() -> str:
    return os.getenv(
        "INVESTICORE_DATABASE_URL",
        f"sqlite:///{_DEFAULT_DB_PATH}",
    )


def create_db_engine(url: str | None = None) -> Engine:
    db_engine = create_engine(url or get_database_url())

    if db_engine.dialect.name == "sqlite":

        @event.listens_for(db_engine, "connect")
        def _enable_foreign_keys(dbapi_connection, _):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return db_engine


def create_session_factory(db_engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=db_engine, expire_on_commit=False)


def init_db(db_engine: Engine) -> None:
    from app.infrastructure.database.models import Base

    if db_engine.dialect.name == "sqlite" and db_engine.url.database:
        Path(db_engine.url.database).parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    Base.metadata.create_all(db_engine)


@contextmanager
def session_scope(
    factory: sessionmaker[Session],
) -> Iterator[Session]:
    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
