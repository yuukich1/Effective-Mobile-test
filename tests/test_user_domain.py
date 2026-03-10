import pytest
from faker import Faker
from src.infrastructure.unit_of_work import SQLAlchemyUnitOfWork

@pytest.mark.asyncio
class TestUserOperations:
    
    async def test_create_user(self, uow: SQLAlchemyUnitOfWork, fake: Faker):
        full_name, email = fake.name(), fake.email()
        
        async with uow:
            user = await uow.users.create({
                "full_name": full_name, 
                "email": email, 
                "password": fake.password()
            })
            await uow.commit()
            
            assert user.id is not None

    async def test_get_user(self, uow: SQLAlchemyUnitOfWork, created_user):
        async with uow:
            user = await uow.users.get(created_user.id)
            assert user is not None
            assert user.email == created_user.email

    async def test_list_users(self, uow: SQLAlchemyUnitOfWork, created_user):
        async with uow:
            users = await uow.users.list()
            assert len(users) > 0

    async def test_get_user_by_email(self, uow: SQLAlchemyUnitOfWork, created_user):
        async with uow:
            user = await uow.users.get_by_email(created_user.email)
            assert user is not None
            assert user.email == created_user.email

    async def test_get_user_by_full_name(self, uow: SQLAlchemyUnitOfWork, created_user):
        async with uow:
            users = await uow.users.get_by_full_name(created_user.full_name)
            assert len(users) > 0

    async def test_update_user(self, uow: SQLAlchemyUnitOfWork, created_user, fake: Faker):
        new_email = fake.email()
        async with uow:
            await uow.users.update(created_user.id, {"email": new_email})
            await uow.commit()
            
            updated_user = await uow.users.get(created_user.id)
            assert updated_user.email == new_email # type: ignore

    async def test_delete_user(self, uow: SQLAlchemyUnitOfWork, created_user):
        async with uow:
            await uow.users.delete(created_user.id)
            await uow.commit()
            
            deleted_user = await uow.users.get(created_user.id)
            assert not deleted_user.is_active # type: ignore