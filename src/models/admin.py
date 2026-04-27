from datetime import datetime
from sqlalchemy import (
    String, Text, BigInteger, Integer, ForeignKey,
    TIMESTAMP, Numeric, CheckConstraint
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from . import Base

class Admin(Base):
    __tablename__ = "admins"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True
    )

    # связь
    user: Mapped["User"] = relationship(back_populates="admin")