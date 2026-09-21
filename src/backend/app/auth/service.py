from sqlmodel import Session, select

from app.core.security import hash_password, verify_password
from app.domain.models import User
from app.domain.roles import Role


def get_user_by_email(session: Session, email: str) -> User | None:
    normalized_email = email.strip().lower()

    return session.exec(
        select(User).where(User.email == normalized_email)
    ).first()


def authenticate_user(
    session: Session,
    email: str,
    password: str,
) -> User | None:
    user = get_user_by_email(session, email)

    if not user or not verify_password(password, user.hashed_password):
        return None

    return user


def register_client(
    session: Session,
    name: str,
    email: str,
    password: str,
) -> User | None:
    normalized_email = email.strip().lower()

    existing_user = get_user_by_email(session, normalized_email)

    if existing_user:
        return None

    user = User(
        name=name.strip(),
        email=normalized_email,
        hashed_password=hash_password(password),
        role=Role.CLIENT,
    )

    session.add(user)
    session.commit()
    session.refresh(user)

    return user