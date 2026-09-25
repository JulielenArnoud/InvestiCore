from datetime import date
from typing import Optional, Dict, Any


class Task:  # Tarefa
    """
    Entidade de Domínio representando uma Tarefa atribuída a um investigador.
    Implementa as operações modeladas no diagrama UML de classes:
    - idTarefa (task_id)
    - descricao (description)
    - status (status)
    - dataLimite (deadline)
    - prioridade (priority)
    """

    def __init__(
        self,
        task_id: Optional[int],
        description: str,
        status: str,
        deadline: date,
        priority: str,
        assigned_investigator_id: Optional[int] = None,
        case_id: Optional[int] = None,
    ):
        """
        Inicializa a entidade Tarefa.
        """
        self.task_id = task_id          # idTarefa
        self.description = description  # descricao
        self.status = status            # status
        self.deadline = deadline        # dataLimite
        self.priority = priority        # prioridade
        self.assigned_investigator_id = assigned_investigator_id
        self.case_id = case_id

    @classmethod
    def criar_tarefa(cls, dados_tarefa: Dict[str, Any]) -> "Task":
        """
        + criarTarefa(dadosTarefa)
        Fábrica de domínio para criação de tarefa a partir de um dicionário de dados.
        """
        return cls(
            task_id=dados_tarefa.get("task_id"),
            description=dados_tarefa["description"],
            status=dados_tarefa.get("status", "Não Atribuída"),
            deadline=dados_tarefa["deadline"],
            priority=dados_tarefa.get("priority", "Média"),
            assigned_investigator_id=dados_tarefa.get("assigned_investigator_id"),
            case_id=dados_tarefa.get("case_id"),
        )

    @classmethod
    def criar_tarefa_com_investigador(
        cls, dados: Dict[str, Any], id_inv: int, status: str = "Pendente"
    ) -> "Task":
        """
        + criarTarefa(dados, idInv, status)
        Fábrica de domínio para criação de tarefa atribuída diretamente a um investigador.
        """
        tarefa = cls.criar_tarefa(dados)
        tarefa.assigned_investigator_id = id_inv
        tarefa.status = status
        return tarefa

    def set_status(self, novo_status: str) -> None:
        """
        + setStatus(status)
        Atualiza o status da tarefa.
        """
        self.status = novo_status

    def validar_restricoes(self, data_referencia: date, limite_tarefas_ativas: int = 3, tarefas_ativas_atuais: int = 0) -> bool:
        """
        + validarRestricoes(data, escala)
        Valida as restrições de negócio (UC01 / UC10):
        - A dataLimite não pode ser anterior à data informada.
        - Um investigador não pode exceder o limite de tarefas ativas.
        """
        if self.deadline < data_referencia:
            raise ValueError("A data limite não pode ser anterior à data atual.")
        if tarefas_ativas_atuais >= limite_tarefas_ativas:
            raise ValueError("O investigador atingiu o limite de tarefas ativas.")
        return True
