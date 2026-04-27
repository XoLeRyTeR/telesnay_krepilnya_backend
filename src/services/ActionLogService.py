from src.repositories.DbRepository import DbRepository
from src.shemas.action_log_shemas import ActionLogDto


class ActionLogService:
    def __init__(self, Repository: DbRepository):
        self.db = Repository

    async def get_all_logs(self, skip: int = 0, limit: int | None = None) -> list[ActionLogDto]:
        logs = await self.db.action_logs.get_list(skip=skip, limit=limit)
        return [
            ActionLogDto(
                id=log.id,
                created_at=log.created_at,
                user_id=log.user_id,
                action=log.action,
                details=log.details,
            )
            for log in logs
        ]

