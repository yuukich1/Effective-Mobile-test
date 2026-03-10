from fastapi import FastAPI
from sqlalchemy import engine
from src.api.user import router as user_router
from src.api.auth import router as auth_router
from src.api.posts import router as post_router
from src.domain.base import BaseSQLModels
from src.infrastructure.connect import async_engine
app = FastAPI()

app.include_router(user_router)
app.include_router(auth_router)
app.include_router(post_router)
# async def init_db():
#     async with async_engine.begin() as conn:
#         await conn.run_sync(BaseSQLModels.metadata.drop_all)
#         await conn.run_sync(BaseSQLModels.metadata.create_all)

# # В startup событии приложения
# @app.on_event("startup")
# async def startup_event():
#     await init_db()