"""
Script de desenvolvimento: cria os 5 usuários de teste (um por perfil), com
os e-mails e senha já usados no mock do frontend

"""

from sqlmodel import Session, select
from app.core.security import hash_password
from app.db import engine, init_db
from app.domain.models import User
from app.domain.roles import Role

TEST_USERS = [
    ("A Cliente", "cliente@investicore.dev", Role.CLIENT),
    ("B Analista", "analista@investicore.dev", Role.BACKOFFICE_ANALYST),
    ("C Chefe", "chefe@investicore.dev", Role.HEAD_OF_INVESTIGATION),
    ("D Investigador", "investigador@investicore.dev", Role.INVESTIGATOR),
    ("E Perito", "perito@investicore.dev", Role.FORENSIC_EXPERT),
]
TEST_PASSWORD = "123456"


def run() -> None:
    init_db()
    with Session(engine) as session:
        created = 0
        for name, email, role in TEST_USERS:
            existing = session.exec(select(User).where(User.email == email)).first()
            if existing:
                continue
            session.add(
                User(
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
