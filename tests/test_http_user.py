from faker import Faker
import pytest 
from httpx import AsyncClient
from pytest_schema import Schema

@pytest.mark.asyncio
class TestAPIUser:


    async def test_registarion(self, client: AsyncClient, fake: Faker):
        password = fake.password()
        data = {
            'full_name': fake.name(), 
            'email': fake.email(), 
            'password': password,
            'password_confirm': password
        }
        response = await client.post('/users/registration', json=data)
        assert response.status_code == 201

        
    async def test_login(self, client: AsyncClient, registred_user):
        login_schema = Schema({
            'access_token': str,
            'refresh_token': str,
            'type': str
        })
        response = await client.post('/auth/login', data={
            'email': registred_user.email, 
            'password': registred_user.password
        },
        headers={'Content-Type': 'application/x-www-form-urlencoded'})
        assert response.status_code == 200
        assert login_schema.validate(response.json())

    async def test_failed_login(self, client: AsyncClient, registred_user, fake: Faker):
        response = await client.post('/auth/login', data={'email': registred_user.email, 'password': fake.password()})
        assert response.status_code == 401
        assert response.json() == {'detail': 'Invalid credentials'}

    async def test_refresh_token(self, client: AsyncClient, loggined_user):
        response = await client.post('/auth/refresh', json={'refresh_token': loggined_user.refresh_token})
        login_schema = Schema({
            'access_token': str,
            'refresh_token': str,
            'type': str
        })
        assert response.status_code == 201
        assert login_schema.validate(response.json())

    async def test_failed_refresh(self, client):
        response = await client.post('/auth/refresh', json={'refresh_token': 'random'})
        assert response.status_code == 401

    async def test_me(self, auth_client: AsyncClient):
        me_schema = Schema({
            'full_name': str,
            'email': str
        })
        response = await auth_client.get('/users/me')
        assert response.status_code == 200
        assert me_schema.validate(response.json())

    async def test_failed_me(self, client: AsyncClient):
        response = await client.get('/users/me')
        assert response.status_code == 401
    
    async def test_exit(self, client: AsyncClient, loggined_user):
        response = await client.delete('/auth/exit', headers={"Authorization": f"Bearer {loggined_user.access_token}"})
        assert response.status_code == 200
        response = await client.post('/auth/refresh', json={'refresh_token': loggined_user.refresh_token})
        assert response.status_code == 401

    async def test_delete_user(self, registred_user, client: AsyncClient):
        response = await client.post('/auth/login', data={
            'email': registred_user.email, 
            'password': registred_user.password
        },
        headers={'Content-Type': 'application/x-www-form-urlencoded'})
        access_token = response.json().get('access_token')
        response = await client.delete('/users/delete', headers={"Authorization": f"Bearer {access_token}"})
        assert response.status_code == 200
        response = await client.post('/auth/login', data={
            'email': registred_user.email, 
            'password': registred_user.password
        })
        assert response.status_code == 401

    async def test_update_user(self, auth_client: AsyncClient, fake: Faker):
        new_data = {'full_name': fake.name(), 'email': fake.email()}
        response = await auth_client.patch('/users/', json=new_data)
        assert response.status_code == 200
        print(response.json())
        assert response.json() == {'message': 'Successfully'}
