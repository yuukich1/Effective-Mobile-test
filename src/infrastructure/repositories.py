from typing import Generic, Optional, Sequence, Type, TypeVar
from sqlalchemy.exc import IntegrityError, NoResultFound
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert, update, delete 
from src.domain.base import AbstractRepository, BaseSQLModels
from src.domain.models import RefreshToken, User, Post
from pydantic import EmailStr

T = TypeVar("T", bound=BaseSQLModels)

class SQLRepository(AbstractRepository[T], Generic[T]):
    
    model: Type[T]

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get(self, id: int) -> Optional[T]:
        stmt = select(self.model).filter_by(id=id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def list(self, limit: int | None = None, offset: int = 0, **kwargs) -> Sequence[T]:
        # kwargs are for filtering, e.g. list(author_id=1) to get all posts by author with id 1
        stmt = select(self.model).filter_by(**kwargs).offset(offset)
        if limit is not None:
            stmt = stmt.limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()
    
    async def create(self, data: dict) -> T:
        stmt = insert(self.model).values(**data).returning(self.model)
        result = await self.session.execute(stmt)
        return result.scalar() # type: ignore

    
    async def update(self, id: int, data: dict) -> Optional[T]:
        stmt = update(self.model).where(self.model.id == id).values(**data).returning(self.model)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def delete(self, id: int) -> None: 
        stmt = delete(self.model).where(self.model.id == id)
        await self.session.execute(stmt)

class UserRepository(SQLRepository[User]):

    model = User

    async def get_by_email(self, email: EmailStr) -> Optional[User]:
        stmt = select(User).filter_by(email=email)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_by_full_name(self, full_name: str) -> Sequence[User]:
        stmt = select(User).filter_by(full_name=full_name)
        result = await self.session.execute(stmt)
        return result.scalars().all()
    
    async def get_by_refresh_token(self, refresh_token: str) -> Optional[User]:
        stmt = select(User).join(RefreshToken, User.id == RefreshToken.user_id).where(RefreshToken.refresh_token == refresh_token)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def delete(self, id: int) -> None: 
        stmt = update(self.model).values(is_active=False).where(self.model.id == id)
        await self.session.execute(stmt)

    
class PostRepository(SQLRepository[Post]):
    
    model = Post

    async def list_by_author(self, author_id: int, limit: int | None = None, offset: int = 0) -> Sequence[Post]:
        stmt = select(Post).filter_by(author_id=author_id).offset(offset)
        if limit is not None:
            stmt = stmt.limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()
    
class RefreshTokenRepository(SQLRepository[RefreshToken]):

    model = RefreshToken

    async def delete_by_refresh_token(self, refresh_token):
        stmt = delete(RefreshToken).where(RefreshToken.refresh_token == refresh_token)
        await self.session.execute(stmt)

    async def delete_by_user_id(self, user_id):
        stmt = delete(RefreshToken).where(RefreshToken.user_id == user_id)
        await self.session.execute(stmt)