from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base

class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    phone = Column(String, unique=True, nullable=False)

    memberships = relationship("Membership", back_populates="client")

class Plan(Base):
    __tablename__ = "plans"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    sessions = Column(Integer, nullable=True)
    days = Column(Integer, nullable=False)
    price = Column(Integer, nullable=False)

    memberships = relationship("Membership", back_populates="plan")

class Membership(Base):
    __tablename__ = "memberships"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    plan_id = Column(Integer, ForeignKey("plans.id"), nullable=False)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime,  nullable=False)
    remaining_sessions = Column(Integer, nullable=True)
    # для обращения к связанным объектам
    client = relationship("Client", back_populates="memberships")
    plan = relationship("Plan", back_populates="memberships")
    visits = relationship("Visit", back_populates="membership")

class Visit(Base):
    __tablename__ = "visits"

    id = Column(Integer, primary_key=True, index=True)
    membership_id = Column(Integer, ForeignKey("memberships.id"), nullable=False)
    visit_date = Column(DateTime, nullable=False)

    membership = relationship("Membership", back_populates="visits")