from __future__ import annotations
from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import (
    BigInteger,String,DateTime,Boolean,ForeignKey,
    UniqueConstraint,Index,Enum,Integer,Computed
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.mysql import TINYINT as MyTINYINT
from app.db import Base

# Enums
class Role(PyEnum):
    user = "user"
    
    # Junior admin
    jadmin = "admin"

    # Senior admin
    sadmin = "sadmin"

class ReservationStatus(PyEnum):
    active = "active"
    released = "released"
    expired = "expired"
    cancelled = "cancelled"

# Users
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(BigInteger,primary_key=True)
    lib_id: Mapped[str] = mapped_column(String(32),unique=True,index=True)
    name: Mapped[str] = mapped_column(String(128),nullable=False)
    role: Mapped[Role] = mapped_column(Enum(Role),nullable=False,default=Role.user)
    is_banned: Mapped[bool] = mapped_column(Boolean,nullable=False,default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime,nullable=False,default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime,nullable=False,default=datetime.utcnow,onupdate=datetime.utcnow)
    
    reservations = relationship("Reservation",back_populates="user",cascade="all,delete-orphan")

# Zones
class Zone(Base):
    __tablename__ = "zones"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    city_code: Mapped[str] = mapped_column(String(3))
    building_no: Mapped[str] = mapped_column(String(2))
    section_no: Mapped[str] = mapped_column(String(2))
    floor_no: Mapped[str] = mapped_column(String(1))
    floor_section_no: Mapped[str] = mapped_column(String(1))
    name: Mapped[str | None] = mapped_column(String(120), nullable=True)

    __table_args__ = (
        UniqueConstraint("city_code","building_no","section_no","floor_no","floor_section_no", name="uq_zone_tuple"),
    )

    desks = relationship("Desk", back_populates="zone", cascade="all,delete-orphan")

# Desks
class Desk(Base):
    __tablename__ = "desks"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    zone_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("zones.id", ondelete="CASCADE"))
    label: Mapped[str | None] = mapped_column(String(32))
    address: Mapped[str] = mapped_column(String(64))  # canonical address string
    qr_token: Mapped[str] = mapped_column(String(64), unique=True, index=True)  # HEX(SHA-256)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    zone = relationship("Zone", back_populates="desks")
    reservations = relationship("Reservation", back_populates="desk", cascade="all,delete-orphan")

# Reservations
class Reservation(Base):
    __tablename__ = "reservations"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    desk_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("desks.id", ondelete="CASCADE"), index=True)
    start_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    end_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    status: Mapped[ReservationStatus] = mapped_column(Enum(ReservationStatus), nullable=False, default=ReservationStatus.active)

    # MySQL: generated column helpful for unique active constraints.
    # On SQLite this becomes a normal column during autogenerate (fine for dev).
    is_active: Mapped[int] = mapped_column(
        MyTINYINT(1) if "mysql" else Integer,
        Computed("CASE WHEN status = 'active' THEN 1 ELSE 0 END", persisted=True),
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint("user_id", "is_active", name="uq_user_active"),  # ≤1 active per user
        UniqueConstraint("desk_id", "is_active", name="uq_desk_active"),  # ≤1 active per desk
        Index("ix_resv_user_start", "user_id", "start_at"),
        Index("ix_resv_desk_active", "desk_id", "is_active"),
    )

    user = relationship("User", back_populates="reservations")
    desk = relationship("Desk", back_populates="reservations")

# (Optional) enforce “≤2 starts/day” with a helper table (we can add later)
# class UserDayUsage(Base): ...
