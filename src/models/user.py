from datetime import datetime
from sqlalchemy import (
    String, Text, TIMESTAMP,  CheckConstraint
)
from sqlalchemy.orm import  Mapped, mapped_column, relationship

from . import Base

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    login: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)

    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False)

    role: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint("role IN ('client','trainer','admin')"),
        nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, default=datetime.utcnow
    )

    # связи 1-к-1
    client: Mapped["Client"] = relationship(back_populates="user", uselist=False)
    trainer: Mapped["Trainer"] = relationship(back_populates="user", uselist=False)
    admin: Mapped["Admin"] = relationship(back_populates="user", uselist=False)