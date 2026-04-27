from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, String, Text, TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column, relationship

from . import Base

if TYPE_CHECKING:
    from .trainer import Trainer
    from .user import User


class TrainerRequest(Base):
    __tablename__ = "trainer_requests"

    __table_args__ = (
        CheckConstraint(
            "status IN ('processing', 'accepted', 'rejected')",
            name="ck_trainer_requests_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    trainer_id: Mapped[int] = mapped_column(
        ForeignKey("trainers.user_id", ondelete="CASCADE"),
        nullable=False,
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    requested_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="processing", nullable=False)

    user: Mapped["User"] = relationship()
    trainer: Mapped["Trainer"] = relationship()


