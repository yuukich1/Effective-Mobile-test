from src.infrastructure.unit_of_work import SQLAlchemyUnitOfWork
from src.appliocation.dto.user import UserCreateDTO, UserResponse, UserUpdateDTO
from src.core.security import *
from loguru import logger
from fastapi import HTTPException

class UserService:
    
    async def registration(self, user: UserCreateDTO, uow: SQLAlchemyUnitOfWork):
        user.password = get_password_hash(user.password)
        async with uow:
            new_user = await uow.users.create(user.model_dump())
            await uow.commit()
            if new_user: 
                logger.info(f'Created new user - {new_user}')
                return new_user
            else:
                raise Exception(f'User {user.email} create failed')
            
    async def get_me(self, user_id: int, uow: SQLAlchemyUnitOfWork):
        async with uow:
            user = await uow.users.get(user_id)
            if not user:
                raise HTTPException(status_code=404)
            return UserResponse(full_name=user.full_name, email=user.email)
        
    async def delete_account(self, user_id: int, uow: SQLAlchemyUnitOfWork):
        async with uow: 
            await uow.users.delete(user_id)
            await uow.commit()
            return
        
    async def list_users(self, uow: SQLAlchemyUnitOfWork):
        async with uow:
            return await uow.users.list()
        
    async def update(self, user_id: int, update_data: UserUpdateDTO,  uow: SQLAlchemyUnitOfWork):
        update_dict: dict = update_data.model_dump(exclude_none=True)
        async with uow:
            if update_data.password:
                user = await uow.users.get(user_id)
                if not verify_password(update_data.password, user.password): # type: ignore
                    raise HTTPException(status_code=400)
            user = await uow.users.update(user_id, update_dict)
            await uow.commit()
            if not user:
                raise HTTPException(status_code=404)
            return {'message': 'Successfully'}
        