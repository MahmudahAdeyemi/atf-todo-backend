"""POST /auth/signup, POST /auth/login, POST /auth/logout, GET /auth/me"""

from fastapi import APIRouter, Response, status

from app.api.deps import CurrentUser, DbSession
from app.schemas import Credentials, LoginRequest, TokenOut, UserOut
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def signup(body: Credentials, db: DbSession):
    user = auth_service.register_user(db, body.email, body.password)
    return auth_service.issue_token(user)  # new users are logged straight in


@router.post("/login", response_model=TokenOut)
def login(body: LoginRequest, db: DbSession):
    user = auth_service.authenticate(db, body.email, body.password)
    return auth_service.issue_token(user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(_user: CurrentUser):
    # Tokens are stateless: the frontend logs out by deleting its stored token.
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser):
    return user
