from typing import Optional
from .base import BaseModel, TimestampMixin


class OrganizationBase(BaseModel):
    name: str
    slug: str
    description: Optional[str] = None


class OrganizationCreate(OrganizationBase):
    pass


class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class Organization(OrganizationBase, TimestampMixin):
    id: int
    is_active: bool = True

    class Config:
        from_attributes = True


class OrganizationResponse(OrganizationBase):
    id: int
    is_active: bool

