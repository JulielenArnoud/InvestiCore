import os
from dataclasses import dataclass
from pathlib import Path

_BACKEND_DIRECTORY = Path(__file__).resolve().parents[2]

from dotenv import load_dotenv

# Lê o arquivo src/backend/.env (se existir). Variáveis já definidas no
# ambiente (ex.: no CI ou no servidor) têm prioridade sobre o arquivo.
load_dotenv()


def _env_bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


@dataclass
class Settings:
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-change-me")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./investicore.db")
    REPORT_ATTACHMENT_DIR: str = os.getenv(
        "REPORT_ATTACHMENT_DIR",
        str(_BACKEND_DIRECTORY / "var" / "report-attachments"),
    )
    EXPENSE_RECEIPT_DIR: str = os.getenv(
        "EXPENSE_RECEIPT_DIR",
        str(_BACKEND_DIRECTORY / "var" / "expense-receipts"),
    )
    # Chave(s) Fernet para criptografia de campos em repouso (RNF-SEG-03).
    # Aceita várias chaves separadas por vírgula: a primeira criptografa e
    # todas descriptografam (permite rotacionar a chave sem perder dados).
    FIELD_ENCRYPTION_KEY: str = os.getenv("FIELD_ENCRYPTION_KEY", "")
    # Em produção, ligar para redirecionar HTTP -> HTTPS e enviar HSTS.
    ENFORCE_HTTPS: bool = _env_bool("ENFORCE_HTTPS", False)

settings = Settings()
