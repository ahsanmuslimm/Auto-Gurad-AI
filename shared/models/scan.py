from typing import Optional, Dict, Any, List
from enum import Enum
from datetime import datetime
from .base import BaseModel, TimestampMixin


class ScanStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ScanType(str, Enum):
    CODE_ANALYSIS = "code_analysis"
    DEPENDENCY = "dependency"
    INFRASTRUCTURE = "infrastructure"
    FULL = "full"


class ScanBase(BaseModel):
    scan_type: ScanType
    status: ScanStatus = ScanStatus.PENDING
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class ScanCreate(BaseModel):
    project_id: int
    scan_type: ScanType
    triggered_by: Optional[str] = "system"  # system, user, webhook


class Scan(ScanBase, TimestampMixin):
    id: int
    project_id: int
    triggered_by: str

    class Config:
        from_attributes = True


class ScanResult(BaseModel):
    scan_id: int
    findings_count: int
    risk_score: float
    findings: List[Dict[str, Any]]
    summary: Dict[str, Any]

