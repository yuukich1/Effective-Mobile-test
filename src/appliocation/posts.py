from src.appliocation.dto.posts import PostCreateDTO
from src.infrastructure.unit_of_work import SQLAlchemyUnitOfWork
from fastapi import HTTPException

class PostsService:

    async def create_post(self, post: PostCreateDTO, user_id: int, uow: SQLAlchemyUnitOfWork):
        new_post_dict: dict = {**post.model_dump(), 'author_id': user_id}
        async with uow:
            new_post = await uow.posts.create(new_post_dict)
            await uow.commit()
            if not new_post:
                raise Exception('Canot create new Post')
            return new_post
        
    async def get_by_id(self, post_id: int, uow: SQLAlchemyUnitOfWork):
        async with uow: 
            post = await uow.posts.get(post_id)
            if not post:
                raise HTTPException(status_code=404)
            return post
        
    async def get_list(self, uow: SQLAlchemyUnitOfWork):
        async with uow:
            return await uow.posts.list()
        
    async def delete(self, post_id: int, user_id: int, uow: SQLAlchemyUnitOfWork):
        async with uow:
            post = await uow.posts.get(post_id)
            if not post.author_id == user_id: # type: ignore
                raise HTTPException(status_code=403)
            await uow.posts.delete(post_id)
            await uow.commit()
            return
        
