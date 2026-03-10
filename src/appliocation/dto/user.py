from pydantic import BaseModel, EmailStr
from typing import Optional

class UserCreateDTO(BaseModel):
    full_name: str
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    full_name: str
    email: str

class UserUpdateDTO(BaseModel):
    full_name: Optional[str]
    email: Optional[str]
    password: Optional[str]