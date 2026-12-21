from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel,ConfigDict , Field

# Клиенты
class ClientCreate(BaseModel):
    name: str
    phone: str

class ClientOut(BaseModel):
    id: int
    name: str
    phone: str

    model_config = ConfigDict(from_attributes=True)

# Тарифы
class PlanOut(BaseModel):
    id: int
    name: str
    sessions: Optional[int]
    days: int
    price: int

    model_config = ConfigDict(from_attributes=True)

# Абонементы
class MembershipCreate(BaseModel):
    plan_id: int

class MembershipOut(BaseModel):
    id: int
    plan_id: int
    start_date: datetime
    end_date: datetime
    remaining_sessions: Optional[int]

    model_config = ConfigDict(from_attributes=True)

# Клиент с активным абонементом
class ClientDetail(BaseModel):
    id: int
    name: str
    phone: str
    active_membership: Optional[MembershipOut] = None

    model_config = ConfigDict(from_attributes=True)

# Посещения
class VisitOut(BaseModel):
    id: int
    visit_date: datetime
    remaining_sessions: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)
