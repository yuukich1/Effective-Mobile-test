from fastapi import APIRouter, Form
from src.api.dependencies import UOWdep, UserDep
from src.api.schemas.user import RefreshTokenRequest
from src.appliocation.auth import AuthService

router = APIRouter(prefix='/auth', tags=['Auth'])

@router.post('/login', status_code =200)
async def login(uow: UOWdep, email: str = Form(...), password: str = Form(...)):
    return await AuthService().login(email, password, uow)

@router.post('/refresh', status_code=201)
async def refresh(request: RefreshTokenRequest, uow: UOWdep):
    return await AuthService().refresh(request.refresh_token, uow)

@router.delete('/exit', status_code=200)
async def exit(user: UserDep, uow: UOWdep):
    return await AuthService().exit(user.get('user_id'), uow) # type: ignore