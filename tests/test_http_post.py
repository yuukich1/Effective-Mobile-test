from faker import Faker
import pytest 
from httpx import AsyncClient
from pytest_schema import Schema

@pytest.mark.asyncio
class TestAPIPosts:

    async def test_create(self, auth_client: AsyncClient, fake: Faker):
        data = {
            'title': fake.text(max_nb_chars=20),
            'content': fake.paragraph()
        }
        response = await auth_client.post('/posts/', json=data)
        assert response.status_code == 201
        assert response.json().get('title') == data.get('title')

    async def test_get_by_id(self, client: AsyncClient, created_post):
        response = await client.get(f'/posts/{created_post.id}')
        assert response.status_code == 200
        assert response.json().get('title') == created_post.title
        response = await client.get(f'/posts/123423432')
        assert response.status_code == 404

    async def test_get_post_list(self, client: AsyncClient, created_post):
        response = await client.get('/posts/')
        assert response.status_code == 200
        assert len(response.json()) > 0

    async def test_delete_post(self, auth_client: AsyncClient, create_api_post):
        response = await auth_client.delete(f'/posts/{create_api_post.id}')
        assert response.status_code == 200
