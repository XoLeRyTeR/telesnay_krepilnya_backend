from sqlalchemy import CheckConstraint, Integer
from sqlalchemy.orm import Mapped, mapped_column

from . import Base


class Tariff(Base):
    __tablename__ = "tariffs"

    id: Mapped[int] = mapped_column(primary_key=True)
    duration_months: Mapped[int] = mapped_column(Integer, unique=True, nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)

    __table_args__ = (
        CheckConstraint("duration_months > 0", name="ck_tariffs_duration_months_positive"),
        CheckConstraint("price >= 0", name="ck_tariffs_price_non_negative"),
    )

