from pydantic import BaseModel, EmailStr
from app.domain.roles import Role

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    name: str
    email: EmailStr
    role: Role

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut