from fastapi.testclient import TestClient

USER_DATA = {
    "email": "test@exemple.com",
    "password": "Pass@1234",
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

    seconde_response = client.post("/auth/register", json=USER_DATA)
    assert seconde_response.status_code == 409
    
    duplicate_user = seconde_response.json()
    assert duplicate_user["detail"] == "Email already registered"


def test_register_short_password(client: TestClient) -> None:
    response = client.post("/auth/register", json={**USER_DATA, "password": "Pass"})
    assert response.status_code == 422