from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

# SQLite para desenvolvimento local
DATABASE_URL = "sqlite:///./investicore.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency generator para injeção de sessão do SQLAlchemy no FastAPI.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
