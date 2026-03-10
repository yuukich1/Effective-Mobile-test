from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from src.core.config import settings

pwd_context = CryptContext(
    schemes=[settings.pwd_context_scheme],
)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password[:72], hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password[:72])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")