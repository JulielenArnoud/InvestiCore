from datetime import date, datetime, timezone
from enum import Enum
from typing import Any, Dict, Optional
from uuid import UUID


MAX_ACTIVE_TASKS_PER_INVESTIGATOR = 3


class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


from app.domain.task_state import state_of


class TaskStatus(str, Enum):
    PENDING = "pending"
    UNASSIGNED = "unassigned"
    IN_PROGRESS = "in_progress"
    AWAITING_APPROVAL = "awaiting_approval"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Task:
    """Task domain entity."""

    def __init__(
        self,
        task_id: Optional[int] = None,
        description: str = "",
        status: str | TaskStatus | None = None,
        deadline: Optional[date] = None,
        priority: str | TaskPriority = TaskPriority.MEDIUM,
        assigned_investigator_id: Optional[int] = None,
        case_id: Optional[int] = None,
        *,
        dossier_id: Optional[UUID] = None,
        title: Optional[str] = None,
        due_date: Optional[date] = None,
        investigator_id: Optional[int] = None,
    ) -> None:
        # Aceita duas assinaturas: a legada (description, deadline,
        # assigned_investigator_id) e a usada pelo AssignTaskUseCase (title,
        # due_date, investigator_id). Se as duas vierem preenchidas, a segunda prevalece.
        self.task_id = task_id
        self.dossier_id = dossier_id
        self.title = title if title is not None else description
        self.description = description
        self.deadline = due_date if due_date is not None else deadline

        if self.deadline is None:
            raise ValueError("A data limite da tarefa é obrigatória.")

        self.priority = priority
        self.assigned_investigator_id = (
            investigator_id
            if investigator_id is not None
            else assigned_investigator_id
        )
        self.case_id = case_id

        if status is None:
            status = (
                TaskStatus.PENDING
                if self.assigned_investigator_id is not None
                else TaskStatus.UNASSIGNED
            )
        self.status = status

        self.created_at = datetime.now(timezone.utc)

    @property
    def id(self) -> Optional[int]:
        """Alias used by the API; the task ID is an integer."""
        return self.task_id

    @id.setter
    def id(self, value: Optional[int]) -> None:
        self.task_id = value

    @property
    def due_date(self) -> date:
        return self.deadline

    @due_date.setter
    def due_date(self, value: date) -> None:
        self.deadline = value

    @property
    def investigator_id(self) -> Optional[int]:
        return self.assigned_investigator_id

    @investigator_id.setter
    def investigator_id(self, value: Optional[int]) -> None:
        self.assigned_investigator_id = value

    @classmethod
    def builder(cls) -> "TaskBuilder":
        """Retorna uma nova instância do TaskBuilder."""
        return TaskBuilder()

    @classmethod
    def criar_tarefa(cls, dados_tarefa: Dict[str, Any]) -> "Task":
        return cls(
            task_id=dados_tarefa.get("task_id"),
            description=dados_tarefa["description"],
            status=dados_tarefa.get("status", "Não Atribuída"),
            deadline=dados_tarefa["deadline"],
            priority=dados_tarefa.get("priority", "Média"),
            assigned_investigator_id=dados_tarefa.get(
                "assigned_investigator_id"
            ),
            case_id=dados_tarefa.get("case_id"),
        )

    @classmethod
    def criar_tarefa_com_investigador(
        cls,
        dados: Dict[str, Any],
        id_inv: int,
        status: str = "Pendente",
    ) -> "Task":
        tarefa = cls.criar_tarefa(dados)
        tarefa.assigned_investigator_id = id_inv
        tarefa.status = status
        return tarefa

    def set_status(self, novo_status: str | TaskStatus) -> None:
        self.status = novo_status

    def submit_for_approval(self) -> None:
        if not state_of(self.status).can_submit_for_approval:
            raise ValueError("Somente tarefas em andamento podem ir para aprovação.")
        self.status = TaskStatus.AWAITING_APPROVAL

    def return_for_revision(self) -> None:
        if not state_of(self.status).can_be_reviewed:
            raise ValueError("Somente tarefas aguardando aprovação podem voltar para revisão.")
        self.status = TaskStatus.IN_PROGRESS

    def complete_after_approval(self) -> None:
        if not state_of(self.status).can_be_reviewed:
            raise ValueError("Somente tarefas aguardando aprovação podem ser concluídas.")
        self.status = TaskStatus.COMPLETED

    def validar_restricoes(
        self,
        data_referencia: date,
        limite_tarefas_ativas: int = MAX_ACTIVE_TASKS_PER_INVESTIGATOR,
        tarefas_ativas_atuais: int = 0,
    ) -> bool:
        if self.deadline < data_referencia:
            raise ValueError("A data limite não pode ser anterior à data atual.")

        if (
            self.assigned_investigator_id is not None
            and tarefas_ativas_atuais >= limite_tarefas_ativas
        ):
            raise ValueError(
                "O investigador atingiu o limite de tarefas ativas."
            )

        return True


class TaskBuilder:
    """Builder Pattern para construção da entidade.

    - Normalizar e sanitizar dados de entrada (remoção de espaços, conversão de enums).
    - Oferecer passos semânticos de negócio (ex: assign_to, as_urgent, for_case, for_dossier).
    - Assegurar a coerência dos estados iniciais (ex: tarefa com investigador nasce PENDING, sem nasce UNASSIGNED).
    - Validar invariantes compostas no momento do build().
    """

    def __init__(self) -> None:
        self.reset()

    def reset(self) -> "TaskBuilder":
        self._task_id: Optional[int] = None
        self._title: Optional[str] = None
        self._description: str = ""
        self._deadline: Optional[date] = None
        self._priority: TaskPriority = TaskPriority.MEDIUM
        self._investigator_id: Optional[int] = None
        self._case_id: Optional[int] = None
        self._dossier_id: Optional[UUID] = None
        self._status: Optional[TaskStatus] = None
        return self

    def with_id(self, task_id: Optional[int]) -> "TaskBuilder":
        self._task_id = task_id
        return self

    def with_title(self, title: str) -> "TaskBuilder":
        cleaned = title.strip() if title else ""
        if not cleaned:
            raise ValueError("O título da tarefa não pode ser vazio.")
        self._title = cleaned
        return self

    def with_description(self, description: str) -> "TaskBuilder":
        self._description = description.strip() if description else ""
        return self

    def with_deadline(self, deadline: date) -> "TaskBuilder":
        self._deadline = deadline
        return self

    def with_due_date(self, due_date: date) -> "TaskBuilder":
        return self.with_deadline(due_date)

    def with_priority(self, priority: str | TaskPriority) -> "TaskBuilder":
        if isinstance(priority, str):
            priority = TaskPriority(priority.lower())
        self._priority = priority
        return self

    def assign_to(self, investigator_id: Optional[int]) -> "TaskBuilder":
        """Passo semântico: atribui a um investigador e alinha o status da tarefa."""
        self._investigator_id = investigator_id
        if investigator_id is not None and self._status is None:
            self._status = TaskStatus.PENDING
        return self

    def with_investigator(self, investigator_id: Optional[int]) -> "TaskBuilder":
        return self.assign_to(investigator_id)

    def as_urgent(self) -> "TaskBuilder":
        """Passo semântico: eleva a prioridade da tarefa para HIGH."""
        self._priority = TaskPriority.HIGH
        return self

    def for_case(self, case_id: Optional[int]) -> "TaskBuilder":
        self._case_id = case_id
        return self

    def with_case(self, case_id: Optional[int]) -> "TaskBuilder":
        return self.for_case(case_id)

    def for_dossier(self, dossier_id: Optional[UUID]) -> "TaskBuilder":
        self._dossier_id = dossier_id
        return self

    def with_dossier(self, dossier_id: Optional[UUID]) -> "TaskBuilder":
        return self.for_dossier(dossier_id)

    def with_status(self, status: str | TaskStatus | None) -> "TaskBuilder":
        if isinstance(status, str):
            status = TaskStatus(status.lower())
        self._status = status
        return self

    def build(self) -> Task:
        # Invariante 1: prazo obrigatório
        if self._deadline is None:
            raise ValueError("A data limite da tarefa é obrigatória.")

        # Invariante 2: se não informou título nem descrição, não há objeto útil
        final_title = self._title or self._description
        if not final_title:
            raise ValueError("A tarefa deve ter ao menos título ou descrição informados.")

        # Invariante 3: alinhamento automático de status se não forçado explicitamente
        final_status = self._status
        if final_status is None:
            final_status = (
                TaskStatus.PENDING
                if self._investigator_id is not None
                else TaskStatus.UNASSIGNED
            )

        return Task(
            task_id=self._task_id,
            description=self._description or final_title,
            status=final_status,
            deadline=self._deadline,
            priority=self._priority,
            assigned_investigator_id=self._investigator_id,
            case_id=self._case_id,
            dossier_id=self._dossier_id,
            title=final_title,
        )

