from typing import Optional
from pydantic import EmailStr
from .base import BaseModel, TimestampMixin


class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    is_active: bool = True


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    is_active: Optional[bool] = None


class User(UserBase, TimestampMixin):
    id: int
    organization_id: Optional[int] = None

    class Config:
        from_attributes = True


class UserResponse(UserBase):
    id: int
    organization_id: Optional[int] = None

