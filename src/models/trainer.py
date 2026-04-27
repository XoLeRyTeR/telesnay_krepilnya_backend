from sqlalchemy import (
    String, Text, Integer, ForeignKey, Numeric
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from . import Base

class Trainer(Base):
    __tablename__ = "trainers"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True
    )

    phone: Mapped[str] = mapped_column(String(20), unique=True)
    photo_base64: Mapped[str | None] = mapped_column(Text, nullable=True)

    specialization: Mapped[str] = mapped_column(String(100))
    experience_years: Mapped[int] = mapped_column(Integer)
    bio: Mapped[str] = mapped_column(Text)
    achievements: Mapped[str] = mapped_column(Text)
    rating: Mapped[float] = mapped_column(Numeric(2, 1))

    # связи
    user: Mapped["User"] = relationship(back_populates="trainer")
    clients: Mapped[list["Client"]] = relationship(back_populates="trainer")