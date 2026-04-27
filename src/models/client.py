from datetime import datetime, timezone

from sqlalchemy import (
    String, ForeignKey, TIMESTAMP
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from . import Base

class Client(Base):
    __tablename__ = "clients"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True
    )
    phone: Mapped[str] = mapped_column(String(20), unique=True)

    trainer_id: Mapped[int | None] = mapped_column(
        ForeignKey("trainers.user_id", ondelete="SET NULL"),
        nullable=True
    )

    subscription_end_at: Mapped[datetime | None] = mapped_column(
        TIMESTAMP,
        nullable=True,
    )
    registered_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, default=lambda: datetime.now()
    )

    # связи
    user: Mapped["User"] = relationship(back_populates="client")
    trainer: Mapped["Trainer"] = relationship(back_populates="clients")