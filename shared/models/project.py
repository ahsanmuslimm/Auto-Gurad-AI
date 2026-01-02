from typing import Optional, List
from enum import Enum
from .base import BaseModel, TimestampMixin


class ProjectType(str, Enum):
    CODE_REPOSITORY = "code_repository"
    INFRASTRUCTURE = "infrastructure"
    CONTAINER = "container"
    MIXED = "mixed"


class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    project_type: ProjectType
    repository_url: Optional[str] = None
    repository_branch: Optional[str] = "main"
    scan_enabled: bool = True
    scan_schedule: Optional[str] = None  # Cron expression


class ProjectCreate(ProjectBase):
    organization_id: int


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    scan_enabled: Optional[bool] = None
    scan_schedule: Optional[str] = None


class Project(ProjectBase, TimestampMixin):
    id: int
    organization_id: int
    last_scan_at: Optional[str] = None

    class Config:
        from_attributes = True


class ProjectResponse(ProjectBase):
    id: int
    organization_id: int
    last_scan_at: Optional[str] = None

