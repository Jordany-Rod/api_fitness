from fastapi import FastAPI, Depends, HTTPException
from fastapi.params import Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Optional

from database import SessionLocal, engine, Base
from models import Client, Plan, Membership, Visit
from schemas import (
    ClientCreate, ClientOut, ClientDetail,
    PlanOut, MembershipCreate, MembershipOut,
    VisitOut
)

app = FastAPI(title="Pulsea - API абонементов фитнес-клуба")

# FastApi вызывает функцию для каждого эндпоинта. Гарантирует, что каждый запрос изолирован
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# При старте приложения создаем таблицы и заполняем тарифы
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Если таблица планов пуста - заполняем по условию
        if db.query(Plan).count() == 0:
            db.add_all([
                Plan(id=1, name="Разовое", sessions=1, days=7, price=1000),
                Plan(id=2, name="8 занятий", sessions=8, days=30, price=6000),
                Plan(id=3, name="Безлимит", sessions=None, days=30, price=9000)
            ])
            db.commit()
    finally:
        db.close()

@app.get("/plans", response_model=List[PlanOut])
def get_plans(db: Session = Depends(get_db)):
    plans = db.query(Plan).all()
    return plans

@app.post("/clients", response_model=ClientOut, status_code=201)
def create_client(client: ClientCreate, db: Session = Depends(get_db)):

    existing = db.query(Client).filter(Client.phone == client.phone).first()
    if existing:
        raise HTTPException(status_code=409, detail="Клиент с таким телефоном уже существует")

    new_client = Client(name=client.name, phone=client.phone)
    db.add(new_client)
    db.commit()
    db.refresh(new_client)

    return new_client

@app.get("/clients/{client_id}", response_model=ClientDetail)
def get_client(client_id: int, db: Session = Depends(get_db)):
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Клиент не найден")

    # Ищем активный абонемент
    now = datetime.now()
    active_membership = (
        db.query(Membership)
        .filter(
            Membership.client_id == client_id,
            Membership.end_date >= now,
            (Membership.remaining_sessions == None) | (Membership.remaining_sessions > 0)
        )
        .first()
    )

    # Возвращаем клиента с активным абонементом
    return ClientDetail(
        id=client.id,
        name=client.name,
        phone=client.phone,
        active_membership=active_membership
    )

@app.post("/clients/{client_id}/memberships", response_model=MembershipOut, status_code=201)
def buy_membership(client_id: int, membership: MembershipCreate, db: Session = Depends(get_db)):
    # Проверка клиента
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Клиент не найден")

    # Проверка тарифа
    plan = db.query(Plan).filter(Plan.id == membership.plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Тариф не найден")

    # Проверка наличия активного абонемента
    now = datetime.now()
    active = (
        db.query(Membership)
        .filter(
            Membership.client_id == client_id,
            Membership.end_date >= now,
            (Membership.remaining_sessions == None) | (Membership.remaining_sessions > 0)
        )
        .first()
    )
    if active:
        raise HTTPException(status_code=409, detail="У клиента уже есть активный абонемент")

    # Создаем абонемент
    new_membership = Membership(
        client_id=client_id,
        plan_id=plan.id,
        start_date=now,
        end_date=now + timedelta(days=plan.days),
        remaining_sessions=plan.sessions
    )
    db.add(new_membership)
    db.commit()
    db.refresh(new_membership)

    return new_membership

@app.post("/clients/{client_id}/visits", response_model=VisitOut, status_code=201)
def mark_visit(client_id: int, db: Session = Depends(get_db)):
    # Проверяем клиента
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Клиент не найден")

    # Ищем активный абонемент
    now = datetime.now()
    membership = (
        db.query(Membership)
        .filter(
            Membership.client_id == client_id,
            Membership.end_date >= now,
            (Membership.remaining_sessions == None) | (Membership.remaining_sessions > 0)
        )
        .first()
    )
    if not membership:
        raise HTTPException(status_code=400, detail="Нет активного абонемента")

    # Списываем занятие (если не безлимит)
    if membership.remaining_sessions is not None:
        membership.remaining_sessions -= 1

    # Создаем визит
    visit = Visit(membership_id=membership.id, visit_date=now)
    db.add(visit)
    db.commit()
    db.refresh(visit)

    # Возвращаем остаток занятий
    return VisitOut(
        id=visit.id,
        visit_date=visit.visit_date,
        remaining_sessions=membership.remaining_sessions
    )

@app.get("/client/{client_id}/visits", response_model=List[VisitOut])
def get_client_visits(client_id: int, db: Session = Depends(get_db)):
    # Проверка наличия клиента
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Клиент не найден")

    # Получаем визиты через связь с абонементами
    visits = (
        db.query(Visit)
        .join(Membership, Visit.membership_id == Membership.id)
        .filter(Membership.client_id == client_id)
        .order_by(Visit.visit_date.desc())
        .all()
    )

    return visits

# поиск клиента по номеру телефона
@app.get("/clients", response_model=ClientOut)
def find_client_by_phone(phone: str, db: Session = Depends(get_db)):
    client = db.query(Client).filter(Client.phone == phone).first()
    if not client:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    return client


