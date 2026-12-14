from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .mixins import DefaultMixin
from .base import Base


class User(Base, DefaultMixin):
    __tablename__ = "users"

    phone: Mapped[str] = mapped_column(
        String(16), unique=True, nullable=False
    )
    hashed_password: Mapped[str] = mapped_column(
        Text, unique=False, nullable=False
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    is_superuser: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    is_verified: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
