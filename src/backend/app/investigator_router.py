from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.auth.dependencies import require_role
from app.domain.models import User
from app.domain.roles import Role

router = APIRouter(prefix="/investigator", tags=["investigator"])

class FieldActivityRequest(BaseModel):
    task_id: int
    description: str
    date: str
    start_time: str
    end_time: str


@router.get("/tasks")
def list_tasks(user: User = Depends(require_role(Role.INVESTIGATOR))):
    return []


@router.post("/field-activities", status_code=status.HTTP_201_CREATED)
def create_field_activity(
    payload: FieldActivityRequest,
    user: User = Depends(require_role(Role.INVESTIGATOR)),
):
    raise HTTPException(501, "Registro depende da persistencia de tarefas e atividades.")
