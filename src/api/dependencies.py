
from typing import Annotated
from fastapi import Depends
from src.appliocation.auth import AuthService
from src.infrastructure.unit_of_work import SQLAlchemyUnitOfWork
from src.infrastructure.connect import async_session_maker

def get_uow():
    return SQLAlchemyUnitOfWork(async_session_maker)

UOWdep = Annotated[SQLAlchemyUnitOfWork, Depends(get_uow)]

AdminDep = Annotated[dict, Depends(AuthService().get_admin_by_jwt)]
UserDep = Annotated[dict, Depends(AuthService().get_user_by_jwt)]