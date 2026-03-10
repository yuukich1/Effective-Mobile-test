import datetime
from typing import ClassVar 

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./test.sql"

    pwd_context_scheme: str = 'bcrypt'

    algorithm: str = 'HS256'
    exp: ClassVar[datetime.timedelta] = datetime.timedelta(minutes=30)
    secret: str = 'fa6fff39acd2ca006a916c8f13ac26e53030582485b919b41b6c2cc843a9477c'
    exp_refresh: ClassVar[datetime.timedelta] = datetime.timedelta(days=60)


    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        
    )

settings = Settings()