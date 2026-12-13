from datetime import date, time
from typing import Optional
from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class CreateTaskDTO(BaseModel):
    """
    DTO for task creation (UC01).
    """
    description: str = Field(..., description="Descrição detalhada da tarefa")
    deadline: date = Field(..., description="Data limite para conclusão")
    priority: str = Field("Média", description="Prioridade (Alta, Média, Baixa)")
    assigned_investigator_id: Optional[int] = Field(None, description="ID do investigador responsável")
    case_id: Optional[int] = Field(None, description="ID do caso associado")


class TaskResponseDTO(BaseModel):
    """
    Response DTO for displaying a task.
    """
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: Optional[str] = None
    description: str
    status: str
    deadline: date
    priority: str
    assigned_investigator_id: Optional[int] = None
    case_id: Optional[int] = None


class RegisterFieldActivityDTO(BaseModel):
    """
    Request DTO for registering a field activity (UC10 / Issue #24).
    """
    description: str = Field(..., description="Descrição do que foi realizado")
    activity_date: date = Field(..., description="Data em que a atividade ocorreu")
    start_time: time = Field(..., description="Horário inicial")
    end_time: time = Field(..., description="Horário final")
    notes: Optional[str] = Field("", description="Notas e observações do investigador")
    location: Optional[str] = Field("", description="Local da atividade de campo")


class FieldActivityResponseDTO(BaseModel):
    """
    Response DTO for a successfully registered field activity.
    """
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(validation_alias=AliasChoices("id", "activity_id"))
    task_id: int
    investigator_id: int
    description: str
    activity_date: date
    start_time: time
    end_time: time
    hours_spent: float
    notes: Optional[str] = ""
    location: Optional[str] = ""
