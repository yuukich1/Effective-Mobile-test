import pytest
from faker import Faker
from src.infrastructure.unit_of_work import SQLAlchemyUnitOfWork



@pytest.mark.asyncio
class TestPostOperation:

    async def test_create_post(self, uow: SQLAlchemyUnitOfWork, created_user, fake: Faker):
        title, content, author_id = fake.text(max_nb_chars=20), fake.paragraph(), created_user.id  
        async with uow:
            post = await uow.posts.create({
                "title": title,
                "content": content,
                "author_id": author_id
            })
            await uow.commit()
            assert post is not None

    async def test_get_post(self, uow: SQLAlchemyUnitOfWork, created_post):
        async with uow:
            post = await uow.posts.get(created_post.id)
            assert post is not None
            assert post.title == created_post.title

    async def test_list_post(self, uow: SQLAlchemyUnitOfWork, created_post):
        async with uow: 
            posts = await uow.posts.list()
            assert len(posts) > 0

    async def test_get_post_by_author_id(self, uow: SQLAlchemyUnitOfWork, created_post):
        async with uow:
            posts = await uow.posts.list_by_author(created_post.author_id)
            assert len(posts) > 0

    async def test_update_post(self, uow: SQLAlchemyUnitOfWork, created_post, fake: Faker):
        new_title = fake.text(max_nb_chars=20)
        async with uow:
            post = await uow.posts.update(created_post.id, {'title': new_title})
            await uow.commit()
            assert post is not None
            assert post.title == new_title

    async def delete_post(self, uow: SQLAlchemyUnitOfWork, created_post):
        async with uow:
            await uow.posts.delete(created_post.id)
            await uow.commit()

            deleted_post = await uow.posts.get(created_post.id)
            assert deleted_post is None
            
