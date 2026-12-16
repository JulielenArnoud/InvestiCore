"""Seed de casos de demonstração (tabela cases) para despesas e faturas.

Uso (na pasta src/backend, com o backend parado ou rodando):
    uv run python -m app.seed_cases
"""

from datetime import date

import app.seed as seed_module
from app.infrastructure.database.models.case_model import CaseModel

# Importa os modelos relacionados para o SQLAlchemy resolver os relacionamentos
from app.infrastructure.database.models.expense_model import ExpenseModel  # noqa: F401
from app.infrastructure.database.models.invoice_model import InvoiceModel  # noqa: F401
from app.infrastructure.database.models.task_model import TaskModel  # noqa: F401

CLIENT_ID = 1  # cliente@investicore.dev

DEMO_CASES = [
    ("Caso Fraude Empresarial", "Investigação de desvio em contratos de fornecedores.", "ALTA"),
    ("Caso Due Diligence Alfa", "Verificação de antecedentes de sócios para fusão.", "MEDIA"),
    ("Caso Perícia Digital Beta", "Análise forense de dispositivos de ex-funcionário.", "ALTA"),
]


def main() -> None:
    session_factory = getattr(seed_module, "SessionLocal", None)
    if session_factory is None:
        raise SystemExit(
            "Não achei SessionLocal em app/seed.py. "
            "Rode: Select-String -Path src\\backend\\app\\seed.py -Pattern 'import|Session'"
        )

    db = session_factory()
    try:
        created = 0
        for title, description, priority in DEMO_CASES:
            exists = (
                db.query(CaseModel)
                .filter(CaseModel.title == title, CaseModel.client_id == CLIENT_ID)
                .first()
            )
            if exists:
                continue
            db.add(
                CaseModel(
                    title=title,
                    description=description,
                    status="ABERTO",
                    opening_date=date.today(),
                    priority=priority,
                    secrecy_level="PADRAO",
                    client_id=CLIENT_ID,
                )
            )
            created += 1
        db.commit()
        print(f"Seed de casos concluído: {created} caso(s) criado(s).")
    finally:
        db.close()


if __name__ == "__main__":
    main()