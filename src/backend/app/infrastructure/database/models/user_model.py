from sqlalchemy import Enum as SAEnum
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.roles import Role
from app.infrastructure.database.base import Base
from app.infrastructure.database.types import EncryptedText


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    # dado pessoal: gravado criptografado (RNF-SEG-03)
    name: Mapped[str] = mapped_column(EncryptedText)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[Role] = mapped_column(SAEnum(Role, native_enum=False, length=40))
