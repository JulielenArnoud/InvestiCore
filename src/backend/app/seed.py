"""
Development script: creates the 5 test users (one per role).

Usage (from src/backend):
    uv run python -m app.seed
"""

from sqlalchemy import select

from app.core.security import hash_password
from app.domain.roles import Role
from app.infrastructure.database.models.user_model import UserModel
from app.infrastructure.database.session import SessionLocal, create_tables

TEST_USERS = [
    ("A Cliente", "cliente@investicore.dev", Role.CLIENT),
    ("B Analista", "analista@investicore.dev", Role.BACKOFFICE_ANALYST),
    ("C Chefe", "chefe@investicore.dev", Role.HEAD_OF_INVESTIGATION),
    ("D Investigador", "investigador@investicore.dev", Role.INVESTIGATOR),
    ("E Perito", "perito@investicore.dev", Role.FORENSIC_EXPERT),
]
# Senha só para desenvolvimento: é gravada direto no banco, sem passar pela
# validação de tamanho mínimo (8) da rota de cadastro.
TEST_PASSWORD = "123456"


def run() -> None:
    create_tables()
    with SessionLocal() as session:
        created = 0
        for name, email, role in TEST_USERS:
            existing = session.execute(
                select(UserModel).where(UserModel.email == email)
            ).scalars().first()
            if existing:
                continue
            session.add(
                UserModel(
                    name=name,
                    email=email,
                    hashed_password=hash_password(TEST_PASSWORD),
                    role=role,
                )
            )
            created += 1
        session.commit()
    print(f"Seed concluído: {created} usuário(s) criado(s) (senha: {TEST_PASSWORD})")


if __name__ == "__main__":
    run()
