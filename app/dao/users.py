from sqlalchemy import select

from app.dao.base import BaseDAO
from app.models.users import User


class UsersDAO(BaseDAO[User]):
    model = User

    async def get_by_phone(self, phone: str) -> User:
        stmt = select(self.model).where(self.model.phone == phone)
        return await self._session.scalar(stmt)
