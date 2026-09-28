import os
from dataclasses import dataclass
from pathlib import Path

_BACKEND_DIRECTORY = Path(__file__).resolve().parents[2]

@dataclass
class Settings:
    # está em desenvolvimento aind
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-change-me")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./investicore.db")
    REPORT_ATTACHMENT_DIR: str = os.getenv(
        "REPORT_ATTACHMENT_DIR",
        str(_BACKEND_DIRECTORY / "var" / "report-attachments"),
    )

settings = Settings()
