from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

_is_sqlite = settings.DATABASE_URL.startswith("sqlite")

engine = create_engine(
    settings.DATABASE_URL,
    # Por padrão o SQLite só aceita a conexão na thread que a criou, e o FastAPI
    # atende rotas síncronas em um pool de threads.
    connect_args={"check_same_thread": False} if _is_sqlite else {},
)

if _is_sqlite:

    # O SQLite só aplica chaves estrangeiras se o PRAGMA for ligado em cada conexão.
    @event.listens_for(engine, "connect")
    def _enable_sqlite_foreign_keys(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Provides one SQLAlchemy session per request (FastAPI dependency)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables() -> None:
    """Creates in SQLite the tables of all models registered in the Base."""
    # Importar o pacote de modelos registra todas as tabelas na Base.
    import app.infrastructure.database.models  # noqa: F401
    from app.infrastructure.database.base import Base

    Base.metadata.create_all(bind=engine)
