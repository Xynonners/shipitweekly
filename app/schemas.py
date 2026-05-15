from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class SummaryBase(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    content: str = Field(min_length=10)
    category_id: int
    published: bool = False


class SummaryCreate(SummaryBase):
    pass


class SummaryUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=180)
    content: str | None = Field(default=None, min_length=10)
    category_id: int | None = None
    published: bool | None = None


class SummaryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    published: bool
    created_at: datetime
    updated_at: datetime
    published_at: datetime | None
    category: CategoryRead


class EmailPayload(BaseModel):
    email: str = Field(min_length=3, max_length=254)


class LoginPayload(BaseModel):
    username: str
    password: str
