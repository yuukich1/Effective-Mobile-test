from typing import List

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import BaseSQLModels

class User(BaseSQLModels):
    __tablename__ = "users"

    full_name: Mapped[str] = mapped_column(nullable=False, index=True)
    email: Mapped[str] = mapped_column(nullable=False, unique=True, index=True)
    password: Mapped[str] = mapped_column(nullable=False)
    role: Mapped[str] = mapped_column(default='user')
    is_active: Mapped[bool] = mapped_column(default=True)

    posts: Mapped[List["Post"]] = relationship(back_populates="author")
    refresh_tokens: Mapped[List["RefreshToken"]] = relationship(back_populates="user")

class Post(BaseSQLModels):
    __tablename__ = "posts"

    title: Mapped[str] = mapped_column(nullable=False, index=True)
    content: Mapped[str] = mapped_column(nullable=False)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    
    author: Mapped["User"] = relationship(back_populates="posts")

class RefreshToken(BaseSQLModels):
    __tablename__ = 'refresh_token'

    refresh_token: Mapped[str] = mapped_column(nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    
    user: Mapped["User"] = relationship(back_populates="refresh_tokens")