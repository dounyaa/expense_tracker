from fastapi.testclient import TestClient
from typing import Any
import pytest

EXPENSE_DATA = {
    "amount": 15.50,
    "category": "Courses",
    "description": "Pain et lait",
}

def create_expense(client: TestClient, auth_headers: dict[str, str], data: dict[str, Any] | None = None) -> dict[str, Any]:
    response = client.post("/expenses/", json=EXPENSE_DATA if data is None else data, headers=auth_headers)

    assert response.status_code == 201

    return response.json()

def test_health_check(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_readiness(client: TestClient) -> None:
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready"}

def test_readiness_failed(client_without_db) -> None:
    response = client_without_db.get("/ready")
    assert response.status_code == 503
    assert response.json() == {"status":"unavailable"}


def test_create_expense(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.post("/expenses/", json=EXPENSE_DATA, headers=auth_headers)
    assert response.status_code == 201

    expense = response.json()
    assert expense["amount"] == EXPENSE_DATA["amount"]
    assert expense["category"] == EXPENSE_DATA["category"]
    assert expense["description"] == EXPENSE_DATA["description"]
    assert isinstance(expense["id"], int)


def test_list_all_expenses(client: TestClient, auth_headers: dict[str, str]) -> None:
    created_expense = create_expense(client, auth_headers)

    response = client.get("/expenses/", headers=auth_headers)
    assert response.status_code == 200

    expenses = response.json()
    assert len(expenses) == 1
    assert expenses[0]["id"] == created_expense["id"]

def test_list_expenses_requires_authentication(client: TestClient) -> None:
    response = client.get("/expenses/")
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"

def test_list_expenses_invalid_token(client: TestClient) -> None:
    headers={"Authorization" : "Bearer invalid_token"}
    response = client.get("/expenses/", headers=headers)
    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials"
    assert response.headers["WWW-Authenticate"] == "Bearer"

def test_list_all_expenses_by_category(client: TestClient, auth_headers: dict[str, str]) -> None:
    create_expense(client, auth_headers)
    created_expense = create_expense(client, auth_headers,{
        "amount": 50.0,
        "category": "Loisirs",
        "description": "Cinéma",
    })

    response = client.get("/expenses/", params={"category": "Loisirs"}, headers=auth_headers)
    assert response.status_code == 200

    expenses = response.json()
    assert len(expenses) == 1
    assert expenses[0]["id"] == created_expense["id"]
    assert expenses[0]["category"] == "Loisirs"


def test_get_expense(client: TestClient, auth_headers: dict[str, str]) -> None:
    created_expense = create_expense(client, auth_headers)
    expense_id = created_expense["id"]

    response = client.get(f"/expenses/{expense_id}", headers=auth_headers)
    assert response.status_code == 200

    expense = response.json()

    assert expense["id"] == expense_id
    assert expense["amount"] == 15.50
    assert expense["category"] == "Courses"

def test_get_expense_not_found(client: TestClient, auth_headers: dict[str, str]) -> None:
    expense_id = 999999
    reponse = client.get(f"/expenses/{expense_id}", headers=auth_headers)
    assert reponse.status_code == 404

def test_update_expense(client: TestClient, auth_headers: dict[str, str]) -> None:
    created_expense = create_expense(client, auth_headers)
    expense_id = created_expense["id"]

    updated_data = {
        "amount": 10.50,
        "category": "Courses",
        "description": "lait",
    }
    response = client.put(f"/expenses/{expense_id}", json=updated_data, headers=auth_headers)
    assert response.status_code == 200

    expense = response.json()
    assert expense["id"] == expense_id
    assert expense["amount"] == 10.50
    assert expense["description"] == "lait"

def test_update_expense_not_found(client: TestClient, auth_headers: dict[str, str]) -> None:
    expense_id = 999999
    updated_data = {
        "amount": 10.50,
        "category": "Courses",
        "description": "lait",
    }
    response = client.put(f"/expenses/{expense_id}", json=updated_data, headers=auth_headers)
    assert response.status_code == 404

def test_delete_expense(client: TestClient, auth_headers: dict[str, str]) -> None:
    created_expense = create_expense(client, auth_headers)
    expense_id = created_expense["id"]

    reponse = client.delete(f"/expenses/{expense_id}", headers=auth_headers)
    assert reponse.status_code == 204

    response = client.get(f"/expenses/{expense_id}", headers=auth_headers)
    assert response.status_code == 404

def test_delete_expense_not_found(client: TestClient, auth_headers: dict[str, str]) -> None:
    expense_id = 999999
    response = client.delete(f"/expenses/{expense_id}", headers=auth_headers)
    assert response.status_code == 404

@pytest.mark.parametrize("invalid_fields", [
    {"amount": -13},
    {"amount": 0},
    {"category": "a"},
    {"description": ""},
    {"amount": -13, "category": "a"},         
    {"amount": 0, "description": ""},
],
    ids=[
        "negative_amount",
        "zero_amount",
        "category_too_short",
        "empty_description",
        "negative_amount_and_short_category",
        "zero_amount_and_empty_description",
    ],)
def test_create_expense_invalid_data(client: TestClient, invalid_fields, auth_headers: dict[str, str]) -> None:
    data = {**EXPENSE_DATA, **invalid_fields}
    response = client.post("/expenses/", json=data, headers=auth_headers)
    assert response.status_code == 422