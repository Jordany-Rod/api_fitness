import pytest
from fastapi.testclient import TestClient

from main import app
from database import SessionLocal, engine, Base
from models import Client, Plan, Membership, Visit

client = TestClient(app)

@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        db.add_all([
            Plan(id=1, name="Разовое", sessions=1, days=7, price=1000),
            Plan(id=2, name="8 занятий", sessions=8, days=30, price=6000),
            Plan(id=3, name="Безлимит", sessions=None, days=30, price=9000),
        ])
        db.commit()

    finally:
        db.close()
    yield

def test_duplicate_phone_returns_409():
    # Создаем клиента
    response = client.post("/clients", json={"name": "Иван", "phone": "7987654321"})
    assert response.status_code == 201

    # Попытка создания клиента с тем же телефоном
    response = client.post("/clients", json={"name": "Анна", "phone": "7987654321"})
    assert response.status_code == 409

def test_visit_decrements_and_then_400():
    # Создаем клиента
    r = client.post("/clients", json={"name": "Иван", "phone": "7987654325"})
    client_id = r.json()["id"]
    # Покупаем тариф разового посещения
    r = client.post(f"/clients/{client_id}/memberships", json={"plan_id": 1})
    assert r.status_code == 201
    # Делаем визит
    r = client.post(f"/clients/{client_id}/visits")
    assert r.status_code == 201
    assert r.json()["remaining_sessions"] == 0
    # Второй визит
    r = client.post(f"/clients/{client_id}/visits")
    assert r.status_code == 400

def test_unlimited_membership_does_not_decrement():
    r = client.post("/clients", json={"name": "Петр", "phone": "7987654326"})
    client_id = r.json()["id"]

    # Покупаем безлимитный абонемент
    r = client.post(f"/clients/{client_id}/memberships", json={"plan_id": 3})
    assert r.status_code == 201

    # Делаем визит remaining_session остается None
    r = client.post(f"/clients/{client_id}/visits")
    assert r.status_code == 201
    assert r.json()["remaining_sessions"] is None

def test_second_active_membership_returns_409():
    r = client.post("/clients", json={"name": "Кирилл", "phone": "7987655555"})
    client_id = r.json()["id"]

    r = client.post(f"/clients/{client_id}/memberships", json={"plan_id": 2})
    assert r.status_code == 201

    r = client.post(f"/clients/{client_id}/memberships", json={"plan_id": 2})
    assert r.status_code == 409