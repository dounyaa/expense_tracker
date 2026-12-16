from fastapi.testclient import TestClient
from app.security import decode_access_token
from unittest.mock import Mock
from app.routers import auth
from pytest import MonkeyPatch

USER_DATA = {
    "email": "test@exemple.com",
    "password": "Pass@1234",
}

LOGIN_DATA = {
    "username": USER_DATA["email"],
    "password": USER_DATA["password"],
}

def test_register_user(client: TestClient) -> None:
    response = client.post("/auth/register", json=USER_DATA)
    assert response.status_code == 201

    user = response.json()
    assert user["email"] == USER_DATA["email"]
    assert isinstance(user["id"], int)
    assert "password" not in user
    assert "hashed_password" not in user 


def test_register_duplicate_email(client: TestClient) -> None:
    response = client.post("/auth/register", json=USER_DATA)
    assert response.status_code == 201

    second_response = client.post("/auth/register", json=USER_DATA)
    assert second_response.status_code == 409
    
    duplicate_user = second_response.json()
    assert duplicate_user["detail"] == "Email already registered"

def test_register_duplicate_email_with_different_case(client: TestClient) -> None:
    response = client.post("/auth/register", json=USER_DATA)
    assert response.status_code == 201

    second_response = client.post("/auth/register", json={**USER_DATA, "email": USER_DATA["email"].upper()})
    assert second_response.status_code == 409
    
    duplicate_user = second_response.json()
    assert duplicate_user["detail"] == "Email already registered"

def test_register_short_password(client: TestClient) -> None:
    response = client.post("/auth/register", json={**USER_DATA, "password": "Pass"})
    assert response.status_code == 422

def test_register_invalid_email(client: TestClient) -> None:
    response = client.post("/auth/register", json={**USER_DATA, "email": "exemple"})
    assert response.status_code == 422

def test_login_success(client: TestClient) -> None:
    register_response = client.post("/auth/register", json=USER_DATA)
    assert register_response.status_code == 201

    login_response = client.post("/auth/login", data=LOGIN_DATA)
    assert login_response.status_code == 200

    token = login_response.json()
    assert "access_token" in token
    assert token["token_type"] == "bearer"

def test_login_wrong_password(client: TestClient) -> None:
    register_response = client.post("/auth/register", json=USER_DATA)
    assert register_response.status_code == 201

    login_response = client.post("/auth/login", data={**LOGIN_DATA, "password": "wrongPassword"})
    assert login_response.status_code == 401
    assert login_response.json()["detail"] == "Invalid email or password"

def test_login_unknown_email(client: TestClient) -> None:
    register_response = client.post("/auth/register", json=USER_DATA)
    assert register_response.status_code == 201

    login_response = client.post("/auth/login", data={**LOGIN_DATA, "username": "unknown@exemple.com"})
    assert login_response.status_code == 401
    assert login_response.json()["detail"] == "Invalid email or password"

def test_login_returns_token_with_correct_subject(client: TestClient) -> None:
    register_response = client.post("/auth/register", json=USER_DATA)
    assert register_response.status_code == 201

    login_response = client.post("/auth/login", data=LOGIN_DATA)
    assert login_response.status_code == 200

    assert register_response.json()["id"] == decode_access_token(login_response.json()["access_token"]) 

def test_login_email_normalization(client: TestClient) -> None:
    register_response = client.post("/auth/register", json=USER_DATA)
    assert register_response.status_code == 201

    login_response = client.post("/auth/login", data={**LOGIN_DATA, "username": USER_DATA["email"].upper()})
    assert login_response.status_code == 200

def test_login_unknown_email_verifies_password(client: TestClient, monkeypatch: MonkeyPatch) -> None:
    fake_verify = Mock(return_value=False)
    monkeypatch.setattr(auth, "verify_password", fake_verify)

    login_response = client.post("/auth/login", data=LOGIN_DATA)
    assert login_response.status_code == 401
    fake_verify.assert_called_once()

def test_login_existing_user_verifies_password(client: TestClient, monkeypatch: MonkeyPatch) -> None:
    register_response = client.post("/auth/register", json=USER_DATA)
    assert register_response.status_code == 201

    fake_verify = Mock(return_value=False)
    monkeypatch.setattr(auth, "verify_password", fake_verify)

    login_response = client.post("/auth/login", data=LOGIN_DATA)
    assert login_response.status_code == 401
    fake_verify.assert_called_once()


    