from faker import Faker
from httpx import ASGITransport, AsyncClient
from pydantic import BaseModel, EmailStr
import pytest
import pytest_asyncio
from src.main import app
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from src.domain.base import BaseSQLModels
from sqlalchemy import event
from src.infrastructure.unit_of_work import SQLAlchemyUnitOfWork

from src.api.dependencies import UOWdep, get_uow


TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture
async def async_session():
    engine = create_async_engine(TEST_DATABASE_URL)

    @event.listens_for(engine.sync_engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    async with engine.begin() as conn:
        await conn.run_sync(BaseSQLModels.metadata.create_all)

    yield engine
    await engine.dispose()

@pytest_asyncio.fixture
async def uow(async_session):
    test_session_factory = async_sessionmaker(
        bind=async_session, class_=AsyncSession, expire_on_commit=False
    )
    
    uow = SQLAlchemyUnitOfWork(test_session_factory)
    return uow

@pytest_asyncio.fixture
async def fake():
    return Faker()

@pytest.fixture
async def created_user(uow: SQLAlchemyUnitOfWork, fake):
    async with uow:
        user = await uow.users.create({
            "full_name": fake.name(),
            "email": fake.email(),
            "password": fake.password()
        })
        await uow.commit()
        await uow.refresh(user)
        return user

@pytest_asyncio.fixture
async def created_post(uow: SQLAlchemyUnitOfWork, created_user, fake):
    async with uow:
        post = await uow.posts.create({
            'title': fake.text(max_nb_chars=20),
            'content': fake.paragraph(),
            'author_id': created_user.id
        })
        await uow.commit()
        await uow.refresh(post)
        return post
    


@pytest_asyncio.fixture
async def app_with_db(async_session):
    test_session_factory = async_sessionmaker(
        bind=async_session, class_=AsyncSession, expire_on_commit=False
    )
    async def get_test_uow():
        return SQLAlchemyUnitOfWork(session_factory=test_session_factory)
    app.dependency_overrides[get_uow] = get_test_uow
    yield app
    app.dependency_overrides.clear()

@pytest_asyncio.fixture
async def client(app_with_db) -> AsyncClient: # type: ignore
    transport = ASGITransport(app=app_with_db)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac # type: ignore

class RegistredUser(BaseModel):
    full_name: str
    email: EmailStr
    password: str

class LoginedUser(BaseModel):
    access_token: str
    refresh_token: str
    type: str

@pytest_asyncio.fixture
async def registred_user(client: AsyncClient, fake: Faker) -> RegistredUser:
    password = fake.password()
    data = {
        'full_name': fake.name(), 
        'email': fake.email(), 
        'password': password,
        'password_confirm': password
    }
    await client.post('/users/registration', json=data)
    return RegistredUser(**data)

@pytest_asyncio.fixture
async def loggined_user(client: AsyncClient, registred_user):
    response = await client.post('/auth/login', data={
            'email': registred_user.email, 
            'password': registred_user.password
        },
        headers={'Content-Type': 'application/x-www-form-urlencoded'})
    return LoginedUser(**response.json())

@pytest_asyncio.fixture
async def auth_client(client: AsyncClient, loggined_user: LoginedUser) -> AsyncClient:
    client.headers.update({
        "Authorization": f"Bearer {loggined_user.access_token}"
    })
    return client

class CreatedPost(BaseModel):
    id: int
    title: str
    content: str
    author_id: int

@pytest_asyncio.fixture
async def create_api_post(auth_client: AsyncClient, fake: Faker):
    data = {
        'title': fake.text(max_nb_chars=20),
        'content': fake.paragraph()
    }
    response = await auth_client.post('/posts/', json=data)
    return CreatedPost(**response.json())