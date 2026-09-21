from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.auth.dependencies import require_role
from app.domain.models import User
from app.domain.roles import Role

router = APIRouter(prefix="/investigator", tags=["investigator"])

_tasks = [
    {"id": 1, "title": "Coletar depoimento", "status": "Em andamento", "priority": "Alta", "deadline": "2026-10-01"},
    {"id": 2, "title": "Analisar evidencias", "status": "Pendente", "priority": "Media", "deadline": "2026-10-05"},
]
_activities: list[dict] = []


class FieldActivityRequest(BaseModel):
    task_id: int
    description: str
    date: str
    start_time: str
    end_time: str


@router.get("/tasks")
def list_tasks(user: User = Depends(require_role(Role.INVESTIGATOR))):
    return _tasks


@router.post("/field-activities", status_code=status.HTTP_201_CREATED)
def create_field_activity(
    payload: FieldActivityRequest,
    user: User = Depends(require_role(Role.INVESTIGATOR)),
):
    task = next((task for task in _tasks if task["id"] == payload.task_id), None)
    if not task or task["status"] != "Em andamento":
        raise HTTPException(400, "A tarefa deve estar em andamento.")
    if payload.end_time <= payload.start_time:
        raise HTTPException(400, "O horario final deve ser posterior ao inicial.")
    activity = payload.model_dump()
    activity["id"] = len(_activities) + 1
    _activities.append(activity)
    return {"message": "Atividade registrada com sucesso.", "activity": activity}
