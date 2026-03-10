from fastapi import APIRouter
from src.api.dependencies import AdminDep, UserDep, UOWdep
from src.api.schemas.posts import PostCreateRequest
from src.appliocation.posts import PostsService

router = APIRouter(prefix='/posts', tags=['Posts'])

@router.post('/', status_code=201)
async def create(uow: UOWdep, user: UserDep, request: PostCreateRequest):
    return await PostsService().create_post(request .to_dto(), user.get('user_id'), uow) # type: ignore

@router.get('/')
async def get_list(uow: UOWdep):
    return await PostsService().get_list(uow)

@router.get('/{id}')
async def get_by_id(id: int, uow: UOWdep):
    return await PostsService().get_by_id(id, uow)

@router.delete('/{id}')
async def delete(id: int, user: UserDep, uow: UOWdep):
    return await PostsService().delete(id, user.get('user_id'), uow) # type: ignore