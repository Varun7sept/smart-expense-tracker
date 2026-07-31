import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.store import store

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_store():
    store._expenses.clear()
    store._next_id = 1
    yield


def test_add_expense():
    response = client.post("/expenses", json={
        "title": "Groceries",
        "amount": 50.0,
        "category": "food",
        "date": "2026-07-31"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Groceries"
    assert data["amount"] == 50.0
    assert data["category"] == "food"


def test_add_expense_invalid_amount():
    response = client.post("/expenses", json={
        "title": "Invalid",
        "amount": -10,
        "category": "food",
        "date": "2026-07-31"
    })
    assert response.status_code == 422


def test_list_expenses():
    client.post("/expenses", json={"title": "A", "amount": 10, "category": "food", "date": "2026-07-31"})
    client.post("/expenses", json={"title": "B", "amount": 20, "category": "transport", "date": "2026-07-31"})
    response = client.get("/expenses")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_list_expenses_empty():
    response = client.get("/expenses")
    assert response.status_code == 200
    assert response.json() == []


def test_filter_by_category():
    client.post("/expenses", json={"title": "A", "amount": 10, "category": "food", "date": "2026-07-31"})
    client.post("/expenses", json={"title": "B", "amount": 20, "category": "transport", "date": "2026-07-31"})
    response = client.get("/expenses?category=food")
    assert len(response.json()) == 1
    assert response.json()[0]["category"] == "food"


def test_search_expenses_in_title():
    client.post("/expenses", json={"title": "Coffee Shop", "amount": 5, "category": "food", "date": "2026-07-31"})
    client.post("/expenses", json={"title": "Bus Fare", "amount": 2, "category": "transport", "date": "2026-07-31"})
    response = client.get("/expenses?search=coffee")
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Coffee Shop"


def test_search_expenses_in_category():
    client.post("/expenses", json={"title": "Bus Fare", "amount": 2, "category": "transport", "date": "2026-07-31"})
    response = client.get("/expenses?search=transport")
    assert len(response.json()) == 1
    assert response.json()[0]["category"] == "transport"


def test_get_expense_by_id():
    client.post("/expenses", json={"title": "A", "amount": 10, "category": "food", "date": "2026-07-31"})
    response = client.get("/expenses/1")
    assert response.status_code == 200
    assert response.json()["title"] == "A"


def test_get_expense_not_found():
    response = client.get("/expenses/999")
    assert response.status_code == 404


def test_update_expense():
    client.post("/expenses", json={"title": "A", "amount": 10, "category": "food", "date": "2026-07-31"})
    response = client.put("/expenses/1", json={"title": "Updated"})
    assert response.status_code == 200
    assert response.json()["title"] == "Updated"
    assert response.json()["amount"] == 10


def test_update_expense_multiple_fields():
    client.post("/expenses", json={"title": "A", "amount": 10, "category": "food", "date": "2026-07-31"})
    response = client.put("/expenses/1", json={"title": "Updated", "amount": 25.0, "category": "transport"})
    assert response.status_code == 200
    assert response.json()["title"] == "Updated"
    assert response.json()["amount"] == 25.0
    assert response.json()["category"] == "transport"


def test_update_expense_not_found():
    response = client.put("/expenses/999", json={"title": "X"})
    assert response.status_code == 404


def test_delete_expense():
    client.post("/expenses", json={"title": "A", "amount": 10, "category": "food", "date": "2026-07-31"})
    response = client.delete("/expenses/1")
    assert response.status_code == 204
    assert client.get("/expenses/1").status_code == 404


def test_delete_expense_not_found():
    response = client.delete("/expenses/999")
    assert response.status_code == 404


def test_get_total():
    client.post("/expenses", json={"title": "A", "amount": 10, "category": "food", "date": "2026-07-31"})
    client.post("/expenses", json={"title": "B", "amount": 20, "category": "food", "date": "2026-07-31"})
    response = client.get("/expenses/total")
    assert response.json()["total"] == 30.0


def test_get_total_empty():
    response = client.get("/expenses/total")
    assert response.json()["total"] == 0.0


def test_get_total_by_category():
    client.post("/expenses", json={"title": "A", "amount": 10, "category": "food", "date": "2026-07-31"})
    client.post("/expenses", json={"title": "B", "amount": 20, "category": "transport", "date": "2026-07-31"})
    client.post("/expenses", json={"title": "C", "amount": 5, "category": "food", "date": "2026-07-31"})
    response = client.get("/expenses/total/by-category")
    data = response.json()
    food_total = next(item for item in data if item["category"] == "food")
    transport_total = next(item for item in data if item["category"] == "transport")
    assert food_total["total"] == 15.0
    assert transport_total["total"] == 20.0


def test_monthly_summary():
    client.post("/expenses", json={"title": "A", "amount": 10, "category": "food", "date": "2026-07-15"})
    client.post("/expenses", json={"title": "B", "amount": 20, "category": "food", "date": "2026-07-20"})
    client.post("/expenses", json={"title": "C", "amount": 5, "category": "transport", "date": "2026-07-25"})
    response = client.get("/expenses/summary/monthly?year=2026&month=7")
    data = response.json()
    assert len(data) == 2
    food = next(item for item in data if item["category"] == "food")
    assert food["total"] == 30.0
    assert food["count"] == 2
    assert food["month"] == "2026-07"


def test_monthly_summary_empty():
    response = client.get("/expenses/summary/monthly?year=2026&month=7")
    assert response.json() == []
