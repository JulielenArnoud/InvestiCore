from sqlmodel import Field, SQLModel
from app.domain.roles import Role

class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    email: str = Field(unique=True, index=True)
    hashed_password: str
    role: Role
