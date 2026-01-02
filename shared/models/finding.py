from typing import Optional, Dict, Any
from enum import Enum
from .base import BaseModel, TimestampMixin


class RiskLevel(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class FindingCategory(str, Enum):
    SECURITY = "security"
    DEPENDENCY = "dependency"
    CODE_QUALITY = "code_quality"
    INFRASTRUCTURE = "infrastructure"
    CONFIGURATION = "configuration"


class FindingBase(BaseModel):
    title: str
    description: str
    category: FindingCategory
    risk_level: RiskLevel
    file_path: Optional[str] = None
    line_number: Optional[int] = None
    rule_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class FindingCreate(FindingBase):
    scan_id: int
    project_id: int


class Finding(FindingBase, TimestampMixin):
    id: int
    scan_id: int
    project_id: int
    is_resolved: bool = False
    resolved_at: Optional[str] = None

    class Config:
        from_attributes = True


class FindingResponse(FindingBase):
    id: int
    scan_id: int
    project_id: int
    is_resolved: bool

