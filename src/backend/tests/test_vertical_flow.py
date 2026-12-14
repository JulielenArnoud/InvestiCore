"""Issue #58: fluxo vertical completo da demonstração.

Percorre pela API os 8 passos do roteiro, com cada perfil fazendo a sua parte,
sem nenhum dado inserido à mão no banco além dos usuários. No meio do roteiro o
"servidor" é reiniciado três vezes (engine, sessões e cliente HTTP novos sobre o
mesmo arquivo SQLite): o que foi feito antes precisa continuar lá.
"""

from __future__ import annotations

from datetime import date, timedelta
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import app.infrastructure.database.models  # noqa: F401  (registra as tabelas)
from app.auth.dependencies import get_current_user
from app.domain.roles import Role
from app.infrastructure.database.base import Base
from app.infrastructure.database.models.user_model import UserModel
from app.infrastructure.database.session import get_db
from app.main import app

USERS = {
    Role.CLIENT: (1, "Maria Cliente", "maria@cliente.dev"),
    Role.BACKOFFICE_ANALYST: (2, "Ana Analista", "ana@investicore.dev"),
    Role.HEAD_OF_INVESTIGATION: (3, "Hugo Chefe", "hugo@investicore.dev"),
    Role.INVESTIGATOR: (4, "Ivo Investigador", "ivo@investicore.dev"),
    Role.FORENSIC_EXPERT: (5, "Paula Perita", "paula@investicore.dev"),
}


class Servidor:
    """Um "processo" do backend: engine e sessões próprias sobre o arquivo do banco."""

    def __init__(self, db_url: str) -> None:
        self.engine = create_engine(db_url, connect_args={"check_same_thread": False})
        Base.metadata.create_all(self.engine)
        self.sessions = sessionmaker(bind=self.engine, autoflush=False)
        self.usuario = None

    def __enter__(self) -> "Servidor":
        def override_get_db():
            db = self.sessions()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        app.dependency_overrides[get_current_user] = lambda: self.usuario
        self.http = TestClient(app)
        return self

    def __exit__(self, *exc) -> None:
        app.dependency_overrides.clear()
        self.engine.dispose()

    def como(self, role: Role) -> TestClient:
        user_id, name, email = USERS[role]
        self.usuario = SimpleNamespace(id=user_id, name=name, email=email, role=role)
        return self.http


@pytest.fixture
def db_url(tmp_path):
    url = f"sqlite:///{tmp_path / 'fluxo.db'}"
    engine = create_engine(url)
    Base.metadata.create_all(engine)
    with sessionmaker(bind=engine)() as session:
        for role, (user_id, name, email) in USERS.items():
            session.add(
                UserModel(id=user_id, name=name, email=email, hashed_password="x", role=role)
            )
        session.commit()
    engine.dispose()
    return url


def test_fluxo_vertical_completo_sobrevive_a_restart(db_url):
    hoje = date.today()

    with Servidor(db_url) as s:
        # 1. Cliente envia a solicitação (rota pública).
        r = s.como(Role.CLIENT).post(
            "/api/v1/investigation-requests",
            json={
                "case_description": "Suspeita de desvio em contratos de fornecedores.",
                "client_name": "Maria Cliente",
                "consent_given": True,
            },
        )
        assert r.status_code == 201, r.text
        request_id = r.json()["id"]

        # 2. Back-Office Analyst aceita, cria o dossiê e vincula uma entidade.
        analista = s.como(Role.BACKOFFICE_ANALYST)
        r = analista.patch(
            f"/api/v1/investigation-requests/{request_id}/status",
            json={"decision": "accepted"},
        )
        assert r.status_code == 200, r.text
        r = analista.post(
            "/api/v1/dossiers",
            json={"investigation_request_id": request_id, "observations": "Prioridade alta."},
        )
        assert r.status_code == 201, r.text
        dossier = r.json()
        assert dossier["case_id"] is not None  # o dossiê abriu o caso
        r = analista.post(
            "/api/v1/investigated-entities",
            json={"name": "Fornecedor X Ltda", "entity_type": "organization",
                  "document": "12.345.678/0001-90"},
        )
        assert r.status_code == 201, r.text
        entity_id = r.json()["id"]
        r = analista.post(f"/api/v1/dossiers/{dossier['id']}/entities", json={"entity_id": entity_id})
        assert r.status_code == 200, r.text

        # 3. Head of Investigation atribui a tarefa ao investigador.
        r = s.como(Role.HEAD_OF_INVESTIGATION).post(
            "/api/v1/task-assignments",
            json={
                "dossier_id": dossier["id"],
                "title": "Campana no fornecedor",
                "description": "Observar a movimentação no endereço do fornecedor.",
                "due_date": str(hoje + timedelta(days=7)),
                "investigator_id": USERS[Role.INVESTIGATOR][0],
            },
        )
        assert r.status_code == 201, r.text
        task_id = r.json()["id"]

    # --- restart 1 ---
    with Servidor(db_url) as s:
        # O dossiê e a entidade vinculada continuam lá.
        r = s.como(Role.BACKOFFICE_ANALYST).get(f"/api/v1/dossiers/{dossier['id']}")
        assert r.status_code == 200, r.text
        assert r.json()["linked_entity_ids"] == [entity_id]

        # 4. Investigador vê a tarefa e registra uma atividade de campo.
        investigador = s.como(Role.INVESTIGATOR)
        r = investigador.get("/api/v1/tasks/")
        assert r.status_code == 200, r.text
        assert task_id in [t["id"] for t in r.json()]
        r = investigador.post(
            f"/api/v1/tasks/{task_id}/activities",
            json={"description": "Campana das 8h às 10h.", "activity_date": str(hoje),
                  "start_time": "08:00:00", "end_time": "10:00:00"},
        )
        assert r.status_code == 201, r.text

        # 5. Perito faz a extração forense e envia a evidência.
        perito = s.como(Role.FORENSIC_EXPERT)
        r = perito.post(
            "/api/v1/forensic-extractions",
            json={"case_id": dossier["case_id"], "device_id": "celular-01"},
        )
        assert r.status_code == 202, r.text
        r = perito.post(
            "/api/v1/evidences",
            data={"dossier_id": dossier["id"]},
            files={"file": ("relatorio-extracao.pdf", b"%PDF-1.4 conteudo", "application/pdf")},
        )
        assert r.status_code == 201, r.text
        evidence_id = r.json()["id"]

    # --- restart 2 ---
    with Servidor(db_url) as s:
        # 6. A evidência é consultada e o acesso fica no log de auditoria.
        investigador = s.como(Role.INVESTIGATOR)
        r = investigador.get(f"/api/v1/evidences/{evidence_id}")
        assert r.status_code == 200, r.text
        r = investigador.get(f"/api/v1/evidences/{evidence_id}/download")
        assert r.status_code == 200
        assert r.content == b"%PDF-1.4 conteudo"  # arquivo íntegro após o restart

        # 7. Despesa registrada no caso do dossiê e fatura gerada.
        analista = s.como(Role.BACKOFFICE_ANALYST)
        r = analista.post(
            "/api/v1/expenses",
            data={"case_id": dossier["case_id"], "description": "Combustível da campana",
                  "amount": "150.00", "expense_date": str(hoje), "expense_type": "TRANSPORTE"},
        )
        assert r.status_code == 201, r.text
        r = analista.post(
            "/api/v1/invoices", json={"case_id": dossier["case_id"], "billing_type": "INTEGRAL"}
        )
        assert r.status_code == 201, r.text
        invoice_id = r.json()["id"]

    # --- restart 3 ---
    with Servidor(db_url) as s:
        r = s.como(Role.INVESTIGATOR).get(f"/api/v1/evidences/{evidence_id}/audit-log")
        assert r.status_code == 200, r.text
        assert [e["action"] for e in r.json()] == ["viewed", "downloaded"]

        # 8. Cliente consulta a própria fatura.
        r = s.como(Role.CLIENT).get("/api/v1/invoices")
        assert r.status_code == 200, r.text
        fatura = next(f for f in r.json() if f["id"] == invoice_id)
        assert fatura["case_id"] == dossier["case_id"]
        assert fatura["total_value"] in ("150.00", 150.0, "150.0")
