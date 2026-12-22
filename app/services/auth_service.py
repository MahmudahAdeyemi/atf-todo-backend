"""Sign-up, login and token lookup."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import AuthenticationError, ConflictError
from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.models import User
from app.schemas import TokenOut, UserOut

EMAIL_TAKEN = "An account with this email already exists."
BAD_LOGIN = "Incorrect email or password."
NOT_LOGGED_IN = "You are not logged in."


def _normalise(email: str) -> str:
    return email.strip().lower()


def issue_token(user: User) -> TokenOut:
    return TokenOut(access_token=create_access_token(user.id), user=UserOut.model_validate(user))


def register_user(db: Session, email: str, password: str) -> User:
    email = _normalise(email)
    if db.scalar(select(User).where(User.email == email)):
        raise ConflictError(EMAIL_TAKEN)

    user = User(email=email, password_hash=hash_password(password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:  # two sign-ups with the same email at the same moment
        db.rollback()
        raise ConflictError(EMAIL_TAKEN) from None
    db.refresh(user)
    return user


def authenticate(db: Session, email: str, password: str) -> User:
    user = db.scalar(select(User).where(User.email == _normalise(email)))
    # Same message for "no such email" and "wrong password", so attackers
    # can't use login to discover which emails are registered.
    if user is None or not verify_password(password, user.password_hash):
        raise AuthenticationError(BAD_LOGIN)
    return user


def user_from_token(db: Session, token: str | None) -> User:
    user_id = decode_access_token(token) if token else None
    user = db.get(User, user_id) if user_id is not None else None
    if user is None:
        raise AuthenticationError(NOT_LOGGED_IN)
    return user
