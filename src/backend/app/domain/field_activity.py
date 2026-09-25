from datetime import date, time, datetime
from typing import Optional


class FieldActivity:
    """
    Entidade de Domínio representando uma Atividade de Campo registrada por um investigador.
    Permite registrar notas, tempo trabalhado e valida regras de período.
    """

    def __init__(
        self,
        activity_id: Optional[int],
        description: str,
        activity_date: Optional[date] = None,
        start_time: Optional[time] = None,
        end_time: Optional[time] = None,
        task_id: Optional[int] = None,
        investigator_id: Optional[int] = None,
        notes: str = "",
        location: str = "",
        hours_spent: Optional[float] = None,
        # Argumentos legados do teste inicial de criação
        execution_date: Optional[date] = None,
        observations: str = "",
    ):
        self.activity_id = activity_id
        self.description = description
        self.task_id = task_id
        self.investigator_id = investigator_id
        self.activity_date = activity_date or execution_date or date.today()
        self.execution_date = self.activity_date
        self.start_time = start_time
        self.end_time = end_time
        self.notes = notes or observations
        self.observations = self.notes
        self.location = location

        if self.start_time is not None and self.end_time is not None:
            self.validar_horarios()
            self.hours_spent = (
                hours_spent if hours_spent is not None else self.calcular_horas_gastas()
            )
        else:
            self.hours_spent = hours_spent or 0.0

    def validar_horarios(self) -> None:
        """
        Valida se o horário final é estritamente posterior ao horário inicial.
        """
        if self.start_time is not None and self.end_time is not None:
            if self.end_time <= self.start_time:
                raise ValueError("O horário final deve ser posterior ao horário inicial.")

    def calcular_horas_gastas(self) -> float:
        """
        Calcula o total de horas gastas com base no horário de início e fim.
        """
        if self.start_time is None or self.end_time is None:
            return 0.0
        start_dt = datetime.combine(self.activity_date, self.start_time)
        end_dt = datetime.combine(self.activity_date, self.end_time)
        diff_seconds = (end_dt - start_dt).total_seconds()
        return round(diff_seconds / 3600.0, 2)

    def verificar_sobreposicao(self, outra_data: date, outro_inicio: time, outro_fim: time) -> bool:
        """
        Verifica se há sobreposição temporal com outro intervalo de atividade no mesmo dia:
        Dois intervalos [A_inicio, A_fim) e [B_inicio, B_fim) se sobrepõem se:
        A_inicio < B_fim and B_inicio < A_fim.
        """
        if self.activity_date != outra_data or self.start_time is None or self.end_time is None:
            return False

        return (self.start_time < outro_fim) and (outro_inicio < self.end_time)