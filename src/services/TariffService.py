from sqlalchemy.exc import SQLAlchemyError

from src.models.tariff import Tariff
from src.repositories.DbRepository import DbRepository
from src.shemas.tariff_shemas import TariffsDto


class TariffService:
    def __init__(self, Repository: DbRepository):
        self.db = Repository

    async def get_tariffs(self) -> TariffsDto:
        tariffs = await self.db.tariffs.get_list()
        prices_by_month = {item.duration_months: item.price for item in tariffs}

        return TariffsDto(
            **{
                "3_month": prices_by_month.get(3, 0),
                "6_month": prices_by_month.get(6, 0),
                "12_month": prices_by_month.get(12, 0),
            }
        )

    async def update_tariffs(self, data: TariffsDto) -> TariffsDto:
        try:
            duration_to_price = {
                3: data.month_3,
                6: data.month_6,
                12: data.month_12,
            }

            for duration, price in duration_to_price.items():
                tariff = await self.db.tariffs.get_by_duration_months(duration)
                if tariff is None:
                    await self.db.tariffs.create(Tariff(duration_months=duration, price=price))
                else:
                    tariff.price = price

            await self.db.save()
            return await self.get_tariffs()
        except SQLAlchemyError:
            await self.db.rollback()
            raise
        except Exception:
            await self.db.rollback()
            raise

