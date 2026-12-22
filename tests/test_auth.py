from tests.conftest import signup


def test_signup_returns_token_and_user(client):
    res = client.post("/auth/signup", json={"email": "Ada@Example.com", "password": "password123"})
    assert res.status_code == 201
    body = res.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"]["email"] == "ada@example.com"  # stored lowercase
    assert "password" not in str(body).lower().replace("password123", "")


def test_duplicate_signup_is_409_even_with_different_case(client):
    signup(client, "ada@example.com")
    res = client.post("/auth/signup", json={"email": "ADA@example.com", "password": "password123"})
    assert res.status_code == 409
    assert res.json()["detail"] == "An account with this email already exists."


def test_signup_empty_fields_give_clear_messages(client):
    res = client.post("/auth/signup", json={"email": "", "password": "password123"})
    assert res.status_code == 422
    assert res.json()["detail"] == "Please enter a valid email address."

    res = client.post("/auth/signup", json={"email": "ada@example.com", "password": ""})
    assert res.status_code == 422
    assert res.json()["detail"] == "Password must be at least 8 characters."

    res = client.post("/auth/signup", json={"email": "ada@example.com"})
    assert res.status_code == 422
    assert res.json()["detail"] == "Password is required."


def test_login_success_and_wrong_password(client):
    signup(client)
    ok = client.post("/auth/login", json={"email": "ada@example.com", "password": "password123"})
    assert ok.status_code == 200
    assert ok.json()["access_token"]

    bad = client.post("/auth/login", json={"email": "ada@example.com", "password": "wrongpass1"})
    assert bad.status_code == 401
    assert bad.json()["detail"] == "Incorrect email or password."

    unknown = client.post("/auth/login", json={"email": "nobody@example.com", "password": "password123"})
    assert unknown.status_code == 401
    assert unknown.json()["detail"] == "Incorrect email or password."


def test_login_empty_password(client):
    res = client.post("/auth/login", json={"email": "ada@example.com", "password": ""})
    assert res.status_code == 422
    assert res.json()["detail"] == "Password is required."


def test_me_requires_valid_token(client, auth):
    assert client.get("/auth/me").status_code == 401
    assert client.get("/auth/me", headers={"Authorization": "Bearer garbage"}).status_code == 401
    res = client.get("/auth/me", headers=auth)
    assert res.status_code == 200
    assert res.json()["email"] == "ada@example.com"


def test_logout(client, auth):
    assert client.post("/auth/logout", headers=auth).status_code == 204
    assert client.post("/auth/logout").status_code == 401


def test_password_is_hashed_in_database(client):
    from sqlalchemy import select

    from app.models import User
    from tests.conftest import TestingSession

    signup(client)
    with TestingSession() as db:
        user = db.scalar(select(User))
        assert user.password_hash != "password123"
        assert user.password_hash.startswith("$2")  # bcrypt
