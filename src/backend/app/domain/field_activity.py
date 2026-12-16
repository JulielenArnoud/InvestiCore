from datetime import date, time, datetime
from typing import Optional


class FieldActivity:
    """
    Domain Entity representing a Field Activity recorded by an investigator.
    Allows recording notes and time worked, and validates period rules.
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
        Validates that the end time is strictly later than the start time.
        """
        if self.start_time is not None and self.end_time is not None:
            if self.end_time <= self.start_time:
                raise ValueError("O horário final deve ser posterior ao horário inicial.")

    def calcular_horas_gastas(self) -> float:
        """
        Calculates the total hours spent based on the start and end times.
        """
        if self.start_time is None or self.end_time is None:
            return 0.0
        # Início e fim são considerados no mesmo dia: atividades que atravessam a
        # meia-noite não são suportadas (validar_horarios exige fim > início).
        start_dt = datetime.combine(self.activity_date, self.start_time)
        end_dt = datetime.combine(self.activity_date, self.end_time)
        diff_seconds = (end_dt - start_dt).total_seconds()
        return round(diff_seconds / 3600.0, 2)

    def verificar_sobreposicao(self, outra_data: date, outro_inicio: time, outro_fim: time) -> bool:
        """
        Checks whether there is a time overlap with another activity interval on the same day:
        Two intervals [A_start, A_end) and [B_start, B_end) overlap if:
        A_start < B_end and B_start < A_end.
        """
        if self.activity_date != outra_data or self.start_time is None or self.end_time is None:
            return False

        return (self.start_time < outro_fim) and (outro_inicio < self.end_time)