from pydantic import BaseModel, EmailStr, Field, field_validator

from app.domain.roles import Role


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        normalized_name = value.strip()

        if len(normalized_name) < 2:
            raise ValueError(
                "O nome deve possuir pelo menos 2 caracteres."
            )

        if not all(
            character.isalpha()
            or character.isspace()
            or character in {"'", "-"}
            for character in normalized_name
        ):
            raise ValueError(
                "O nome deve conter apenas letras, espaços, hífens ou apóstrofos."
            )

        return normalized_name

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: EmailStr) -> EmailStr:
        local_part = str(value).split("@", 1)[0]

        if local_part.isdigit():
            raise ValueError(
                "O e-mail não pode possuir apenas números antes do @."
            )

        return value


class UserOut(BaseModel):
    id: int | None = None
    name: str
    email: EmailStr
    role: Role


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut