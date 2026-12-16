"""Rótulos em português usados para gravar e exibir status e prioridade."""

from app.domain.task import TaskPriority, TaskStatus

STATUS_LABELS = {
    TaskStatus.PENDING: "Pendente",
    TaskStatus.UNASSIGNED: "Não Atribuída",
    TaskStatus.IN_PROGRESS: "Em andamento",
    TaskStatus.AWAITING_APPROVAL: "Aguardando aprovação",
    TaskStatus.COMPLETED: "Concluída",
    TaskStatus.CANCELLED: "Cancelada",
}

PRIORITY_LABELS = {
    TaskPriority.LOW: "Baixa",
    TaskPriority.MEDIUM: "Média",
    TaskPriority.HIGH: "Alta",
}


def status_label(value) -> str:
    if isinstance(value, TaskStatus):
        return STATUS_LABELS[value]
    return str(value)


def priority_label(value) -> str:
    if isinstance(value, TaskPriority):
        return PRIORITY_LABELS[value]
    return str(value)