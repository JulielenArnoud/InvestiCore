from fastapi import APIRouter, Depends

from app.auth.dependencies import get_current_user, require_role
from app.domain.roles import Role
from app.infrastructure.database.models.user_model import UserModel as User

router = APIRouter(tags=["exemplo"])

@router.get("/atribuir-tarefas")
def assign_tasks_placeholder(
    user: User = Depends(require_role(Role.HEAD_OF_INVESTIGATION)),
):
    return {"message": f"Acesso liberado para {user.name} ({user.role.value})"}


@router.get("/me")
def get_current_user_info(user: User = Depends(get_current_user)):
    return {"name": user.name, "email": user.email, "role": user.role.value}