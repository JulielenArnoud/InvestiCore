"""
Development script: creates the 5 test users (one per role) and rich demonstration data.

Usage (from src/backend):
    uv run python -m app.seed
"""

from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
import uuid
from sqlalchemy import select

from app.core.security import hash_password
from app.domain.investigation_request import RequestStatus
from app.domain.invoice import PaymentStatus
from app.domain.roles import Role
from app.infrastructure.database.models.case_model import CaseModel
from app.infrastructure.database.models.expense_model import ExpenseModel
from app.infrastructure.database.models.field_activity_model import FieldActivityModel
from app.infrastructure.database.models.investigated_entity_model import (
    InvestigatedEntityModel,
    normalize_document,
)
from app.infrastructure.database.models.investigation_request_model import (
    InvestigationRequestModel,
)
from app.infrastructure.database.models.invoice_model import InvoiceModel
from app.infrastructure.database.models.task_model import TaskModel
from app.infrastructure.database.models.user_model import UserModel
from app.infrastructure.database.session import SessionLocal, create_tables

TEST_USERS = [
    ("Ana Souza", "cliente@investicore.dev", Role.CLIENT),
    ("Bruno Lima", "analista@investicore.dev", Role.BACKOFFICE_ANALYST),
    ("Carla Mendes", "chefe@investicore.dev", Role.HEAD_OF_INVESTIGATION),
    ("Diego Rocha", "investigador@investicore.dev", Role.INVESTIGATOR),
    ("Elisa Costa", "perito@investicore.dev", Role.FORENSIC_EXPERT),
]
TEST_PASSWORD = "123456"


def run() -> None:
    create_tables()
    with SessionLocal() as session:
        # 1. Usuários
        users_map = {}
        for name, email, role in TEST_USERS:
            user = session.execute(
                select(UserModel).where(UserModel.email == email)
            ).scalars().first()
            if not user:
                user = UserModel(
                    name=name,
                    email=email,
                    hashed_password=hash_password(TEST_PASSWORD),
                    role=role,
                )
                session.add(user)
                session.flush()
            users_map[role] = user

        client_user = users_map[Role.CLIENT]
        investigator_user = users_map[Role.INVESTIGATOR]

        # 2. Casos
        today = date.today()
        cases = session.execute(select(CaseModel)).scalars().all()
        if not cases:
            case1 = CaseModel(
                title="Fraude Contábil e Desvios - Alpha Corp",
                description="Auditoria e investigação financeira sobre desvios sistemáticos identificados na filial Sul.",
                status="ABERTO",
                opening_date=today - timedelta(days=15),
                priority="ALTA",
                secrecy_level="PADRAO",
                client_id=client_user.id,
            )
            case2 = CaseModel(
                title="Varredura Eletrônica e Contraespionagem - Nexus Tech",
                description="Verificação de escutas e vazamento de propriedade intelectual em salas de reunião.",
                status="ABERTO",
                opening_date=today - timedelta(days=7),
                priority="MEDIA",
                secrecy_level="CONFIDENCIAL",
                client_id=client_user.id,
            )
            case3 = CaseModel(
                title="Due Diligence Pré-Aquisição - Beta Global",
                description="Auditoria cadastral e levantamento patrimonial de sócios e diretores.",
                status="CONCLUIDO",
                opening_date=today - timedelta(days=30),
                closing_date=today - timedelta(days=5),
                priority="BAIXA",
                secrecy_level="PADRAO",
                client_id=client_user.id,
            )
            session.add_all([case1, case2, case3])
            session.flush()
        else:
            case1 = cases[0]
            case2 = cases[1] if len(cases) > 1 else cases[0]
            case3 = cases[2] if len(cases) > 2 else cases[0]

        # 3. Solicitações de Investigação (UC09)
        existing_req = session.execute(select(InvestigationRequestModel)).scalars().first()
        if not existing_req:
            req1 = InvestigationRequestModel(
                id=str(uuid.uuid4()),
                case_description="Suspeita de fraudes e adulteração de notas fiscais por gestores internos.",
                client_name="Ana Souza",
                status=RequestStatus.ACCEPTED.value,
                consent_given=True,
                consent_at=datetime.now(UTC) - timedelta(days=16),
                created_at=datetime.now(UTC) - timedelta(days=16),
                decided_at=datetime.now(UTC) - timedelta(days=15),
            )
            req2 = InvestigationRequestModel(
                id=str(uuid.uuid4()),
                case_description="Vazamento de dados estratégicos e concorrência desleal por ex-funcionários.",
                client_name="Carlos Drummond",
                status=RequestStatus.PENDING.value,
                consent_given=True,
                consent_at=datetime.now(UTC) - timedelta(days=1),
                created_at=datetime.now(UTC) - timedelta(days=1),
            )
            session.add_all([req1, req2])

        # 4. Entidades Investigadas (UC22)
        existing_entity = session.execute(select(InvestigatedEntityModel)).scalars().first()
        if not existing_entity:
            e1_doc = "012.345.678-99"
            e2_doc = "12.345.678/0001-90"
            entity1 = InvestigatedEntityModel(
                name="Roberto Guimarães (Ex-Diretor Financeiro)",
                type="Pessoa",
                document=e1_doc,
                document_key=normalize_document(e1_doc),
                address="Av. Paulista, 1500, Apto 82 - São Paulo/SP",
            )
            entity2 = InvestigatedEntityModel(
                name="Alpha Logística & Consultoria Ltda",
                type="Organização",
                document=e2_doc,
                document_key=normalize_document(e2_doc),
                address="Rua dos Andradas, 800, Sala 401 - Porto Alegre/RS",
            )
            session.add_all([entity1, entity2])

        # 5. Tarefas e Atividades de Campo (UC10/UC11)
        existing_task = session.execute(select(TaskModel)).scalars().first()
        if not existing_task:
            task1 = TaskModel(
                title="Auditoria de extratos bancários e notas fiscais",
                description="Conferência de livros contábeis e notas fiscais emitidas no período suspeito.",
                status="Em Andamento",
                deadline=today + timedelta(days=5),
                priority="Alta",
                case_id=case1.id,
                assigned_investigator_id=investigator_user.id,
            )
            task2 = TaskModel(
                title="Perícia forense em discos de notebooks corporativos",
                description="Extração e cópia bit-a-bit dos dados com cálculo de integridade SHA-256.",
                status="Concluída",
                deadline=today - timedelta(days=2),
                priority="Média",
                case_id=case1.id,
                assigned_investigator_id=investigator_user.id,
            )
            session.add_all([task1, task2])
            session.flush()

            act1 = FieldActivityModel(
                task_id=task1.id,
                investigator_id=investigator_user.id,
                description="Diligência presencial no cartório e conferência de livros fiscais.",
                activity_date=today - timedelta(days=3),
                start_time=time(9, 0),
                end_time=time(13, 30),
                hours_spent=4.5,
                notes="Coletadas cópias autenticadas de livros fiscais.",
                location="Cartório Central - São Paulo/SP",
            )
            act2 = FieldActivityModel(
                task_id=task2.id,
                investigator_id=investigator_user.id,
                description="Varredura forense e busca de palavras-chave em setores de disco.",
                activity_date=today - timedelta(days=2),
                start_time=time(14, 0),
                end_time=time(20, 0),
                hours_spent=6.0,
                notes="Identificados 3 fragmentos de e-mails excluídos de interesse investigativo.",
                location="Laboratório de Forense",
            )
            session.add_all([act1, act2])

        # 6. Despesas e Faturas (UC07, UC04, UC14)
        existing_expenses = session.execute(select(ExpenseModel)).scalars().first()
        if not existing_expenses:
            # Caso 1: 3 despesas PENDENTES de faturamento (para demonstrar registro e geração)
            exp1 = ExpenseModel(
                case_id=case1.id,
                description="Passagens aéreas e transporte para diligência da equipe em filial",
                amount=Decimal("850.00"),
                date=today - timedelta(days=4),
                expense_type="TRANSPORTE",
                receipt_filename="bilhete_aereo_sp.pdf",
            )
            exp2 = ExpenseModel(
                case_id=case1.id,
                description="Hospedagem 2 diárias de perito e investigador em São Paulo",
                amount=Decimal("620.00"),
                date=today - timedelta(days=3),
                expense_type="HOSPEDAGEM",
                receipt_filename="nota_fiscal_hotel.pdf",
            )
            exp3 = ExpenseModel(
                case_id=case1.id,
                description="Emissão de certidões e averbações em cartórios de imóveis",
                amount=Decimal("240.50"),
                date=today - timedelta(days=1),
                expense_type="CARTORIO",
                receipt_filename="recibo_emolumentos_cartorio.pdf",
            )
            session.add_all([exp1, exp2, exp3])
            session.flush()

            # Caso 2: 1 fatura PENDENTE com 2 despesas consolidadas (para cliente consultar e pagar)
            inv1 = InvoiceModel(
                case_id=case2.id,
                total_value=Decimal("1380.00"),
                informational_hours=Decimal("8.00"),
                issue_date=today - timedelta(days=2),
                payment_status=PaymentStatus.PENDING,
            )
            session.add(inv1)
            session.flush()

            exp4 = ExpenseModel(
                case_id=case2.id,
                invoice_id=inv1.id,
                description="Locação de equipamento de varredura de radiofrequência",
                amount=Decimal("1200.00"),
                date=today - timedelta(days=5),
                expense_type="TRANSPORTE",
                receipt_filename="contrato_locacao_varredura.pdf",
            )
            exp5 = ExpenseModel(
                case_id=case2.id,
                invoice_id=inv1.id,
                description="Alimentação de equipe de campo durante diligência técnica",
                amount=Decimal("180.00"),
                date=today - timedelta(days=4),
                expense_type="ALIMENTACAO",
                receipt_filename="comprovante_refeicoes.pdf",
            )
            session.add_all([exp4, exp5])

            # Caso 3: 1 fatura já PAGA no histórico
            inv2 = InvoiceModel(
                case_id=case3.id,
                total_value=Decimal("770.00"),
                informational_hours=Decimal("12.00"),
                issue_date=today - timedelta(days=10),
                payment_status=PaymentStatus.PAID,
            )
            session.add(inv2)
            session.flush()

            exp6 = ExpenseModel(
                case_id=case3.id,
                invoice_id=inv2.id,
                description="Custas de pesquisas em juntas comerciais e cartórios",
                amount=Decimal("450.00"),
                date=today - timedelta(days=14),
                expense_type="CARTORIO",
                receipt_filename="taxas_junta_comercial.pdf",
            )
            exp7 = ExpenseModel(
                case_id=case3.id,
                invoice_id=inv2.id,
                description="Deslocamento terrestre e combustível para vistoria de imóvel",
                amount=Decimal("320.00"),
                date=today - timedelta(days=12),
                expense_type="TRANSPORTE",
                receipt_filename="combustivel_e_pedagios.pdf",
            )
            session.add_all([exp6, exp7])

        session.commit()
    print("Seed concluído: Usuários, Casos, Solicitações, Tarefas, Despesas e Faturas gerados com sucesso!")
    print(f"Senha de todos os usuários: {TEST_PASSWORD}")


if __name__ == "__main__":
    run()
