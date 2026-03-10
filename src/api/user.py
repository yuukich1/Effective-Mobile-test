from fastapi import APIRouter
from src.api.dependencies import AdminDep, UOWdep, UserDep
from src.api.schemas.user import UserCreateRequest, UserUpdateRequest
from src.appliocation.users import UserService
from src.appliocation.auth import AuthService
router = APIRouter(prefix='/users', tags=['Users'])

@router.post('/registration',status_code=201)
async def registration(user: UserCreateRequest, uow: UOWdep):
    return await UserService().registration(user=user.to_dto(), uow=uow)

@router.get('/me', status_code=200)
async def me(uow: UOWdep, user: UserDep):
    return await UserService().get_me(user.get('user_id'), uow)  # type: ignore

@router.delete('/delete', status_code=200)
async def delete_account(uow: UOWdep, user: UserDep):
    await AuthService().exit(user.get('user_id'), uow) # type: ignore
    return await UserService().delete_account(user.get('user_id'), uow) # type: ignore

@router.get('/')
async def list_users(uow: UOWdep, admin: AdminDep):
    return await UserService().list_users(uow)

@router.patch('/')
async def update(uow: UOWdep, user: UserDep, request: UserUpdateRequest):
    return await UserService().update(user.get('user_id'), request.to_dto(), uow) # type: ignore
    