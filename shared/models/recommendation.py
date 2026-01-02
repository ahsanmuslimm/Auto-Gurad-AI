from typing import Optional, Dict, Any
from .base import BaseModel, TimestampMixin
from .finding import RiskLevel


class RecommendationBase(BaseModel):
    title: str
    description: str
    action_type: str  # upgrade, remove, fix, configure
    priority: RiskLevel
    estimated_effort: Optional[str] = None  # low, medium, high
    metadata: Optional[Dict[str, Any]] = None


class RecommendationCreate(RecommendationBase):
    finding_id: int
    project_id: int


class Recommendation(RecommendationBase, TimestampMixin):
    id: int
    finding_id: int
    project_id: int
    is_applied: bool = False
    applied_at: Optional[str] = None

    class Config:
        from_attributes = True


class RecommendationResponse(RecommendationBase):
    id: int
    finding_id: int
    project_id: int
    is_applied: bool

