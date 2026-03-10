from pydantic import BaseModel
from src.appliocation.dto.posts import PostCreateDTO

class PostCreateRequest(BaseModel):
    title: str
    content: str

    def to_dto(self) -> PostCreateDTO:
        return PostCreateDTO(**self.model_dump())