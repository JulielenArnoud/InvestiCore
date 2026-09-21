from datetime import date, time
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class CreateTaskDTO(BaseModel):
    """
    DTO para criação de tarefa (UC01).
    """
    description: str = Field(..., description="Descrição detalhada da tarefa")
    deadline: date = Field(..., description="Data limite para conclusão")
    priority: str = Field("Média", description="Prioridade (Alta, Média, Baixa)")
    assigned_investigator_id: Optional[int] = Field(None, description="ID do investigador responsável")
    case_id: Optional[int] = Field(None, description="ID do caso associado")


class TaskResponseDTO(BaseModel):
    """
    DTO de resposta para exibição de tarefa.
    """
    model_config = ConfigDict(from_attributes=True)

    id: int
    description: str
    status: str
    deadline: date
    priority: str
    assigned_investigator_id: Optional[int] = None
    case_id: Optional[int] = None


class RegisterFieldActivityDTO(BaseModel):
    """
    DTO para requisição de registro de atividade de campo (UC10 / Issue #24).
    """
    description: str = Field(..., description="Descrição do que foi realizado")
    activity_date: date = Field(..., description="Data em que a atividade ocorreu")
    start_time: time = Field(..., description="Horário inicial")
    end_time: time = Field(..., description="Horário final")
    notes: Optional[str] = Field("", description="Notas e observações do investigador")
    location: Optional[str] = Field("", description="Local da atividade de campo")


class FieldActivityResponseDTO(BaseModel):
    """
    DTO de resposta de atividade de campo registrada com sucesso.
    """
    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: int
    investigator_id: int
    description: str
    activity_date: date
    start_time: time
    end_time: time
    hours_spent: float
    notes: Optional[str] = ""
    location: Optional[str] = ""
