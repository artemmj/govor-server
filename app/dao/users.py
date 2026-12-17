from app.dao.base import BaseDAO
from app.models.users import User


class UsersDAO(BaseDAO[User]):
    model = User
