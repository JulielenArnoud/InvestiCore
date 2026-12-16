from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.domain.roles import Role
from app.infrastructure.database.models.user_model import UserModel


def get_user_by_email(session: Session, email: str) -> UserModel | None:
    normalized_email = email.strip().lower()

    return session.execute(
        select(UserModel).where(UserModel.email == normalized_email)
    ).scalars().first()


def authenticate_user(
    session: Session,
    email: str,
    password: str,
) -> UserModel | None:
    user = get_user_by_email(session, email)

    if not user or not verify_password(password, user.hashed_password):
        return None

    return user


def register_client(
    session: Session,
    name: str,
    email: str,
    password: str,
) -> UserModel | None:
    normalized_email = email.strip().lower()

    if get_user_by_email(session, normalized_email):
        return None

    user = UserModel(
        name=name.strip(),
        email=normalized_email,
        hashed_password=hash_password(password),
        role=Role.CLIENT,
    )

    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        # duas requisições simultâneas com o mesmo e-mail
        session.rollback()
        return None
    session.refresh(user)

    return user
