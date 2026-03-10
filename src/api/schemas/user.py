from pydantic import BaseModel, EmailStr, Field, model_validator
from typing import Optional, Self
from src.appliocation.dto.user import UserCreateDTO, UserUpdateDTO

class UserCreateRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str = Field(..., max_length=72)
    password_confirm: str = Field(..., max_length=72)

    @model_validator(mode='after')
    def check_password_match(self) -> Self:
        if self.password != self.password_confirm:
            raise ValueError('Password do not match')
        return self

    def to_dto(self) -> UserCreateDTO:
        return UserCreateDTO(**self.model_dump())

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class UserUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = Field(None, max_length=72)
    password_confirm: Optional[str] = Field(None, max_length=72)

    @model_validator(mode='after')
    def check_password_match(self) -> Self:
        if self.password and self.password !=self.password_confirm:
            raise ValueError('Password do not match')
        return self
    
    def to_dto(self) -> UserUpdateDTO:
        return UserUpdateDTO(**self.model_dump())
