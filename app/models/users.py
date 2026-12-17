from datetime import date

from sqlalchemy import Boolean, String, Text, Date
from sqlalchemy.orm import Mapped, mapped_column

from .mixins import DefaultMixin
from .base import Base


class User(Base, DefaultMixin):
    __tablename__ = "users"

    phone: Mapped[str] = mapped_column(String(16), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(Text, unique=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_banned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    first_name: Mapped[str] = mapped_column(String(32), nullable=True)
    last_name: Mapped[str] = mapped_column(String(32), nullable=True)
    birth_date: Mapped[date] = mapped_column(Date, nullable=True)
    about: Mapped[str] = mapped_column(Text, nullable=True)
