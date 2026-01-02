"""
Project Registry Service - Manages registered projects and repositories
"""
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Enum
from pydantic import BaseModel
from typing import Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from shared.database.connection import get_db, Base, engine
from shared.database.base import TimestampMixin
from shared.models.project import ProjectType

app = FastAPI(title="Project Registry Service", version="1.0.0")


# Database Models
class Project(Base, TimestampMixin):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    description = Column(String, nullable=True)
    project_type = Column(Enum(ProjectType), nullable=False)
    repository_url = Column(String, nullable=True)
    repository_branch = Column(String, default="main")
    scan_enabled = Column(Boolean, default=True)
    scan_schedule = Column(String, nullable=True)  # Cron expression
    last_scan_at = Column(DateTime, nullable=True)


# Pydantic Models
class ProjectCreate(BaseModel):
    name: str
    organization_id: int
    description: Optional[str] = None
    project_type: ProjectType
    repository_url: Optional[str] = None
    repository_branch: Optional[str] = "main"
    scan_enabled: bool = True
    scan_schedule: Optional[str] = None


class ProjectResponse(BaseModel):
    id: int
    name: str
    organization_id: int
    description: Optional[str] = None
    project_type: ProjectType
    repository_url: Optional[str] = None
    repository_branch: str
    scan_enabled: bool
    scan_schedule: Optional[str] = None
    last_scan_at: Optional[str] = None

    class Config:
        from_attributes = True


# Initialize database
Base.metadata.create_all(bind=engine)


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "project"}


@app.get("/projects")
async def list_projects(organization_id: Optional[int] = None, db: Session = Depends(get_db)):
    """List projects"""
    query = db.query(Project)
    if organization_id:
        query = query.filter(Project.organization_id == organization_id)
    projects = query.all()
    return [ProjectResponse.from_orm(project) for project in projects]


@app.post("/projects", response_model=ProjectResponse)
async def create_project(project_data: ProjectCreate, db: Session = Depends(get_db)):
    """Create project"""
    project = Project(**project_data.dict())
    db.add(project)
    db.commit()
    db.refresh(project)
    
    return ProjectResponse.from_orm(project)


@app.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: int, db: Session = Depends(get_db)):
    """Get project"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return ProjectResponse.from_orm(project)


@app.put("/projects/{project_id}", response_model=ProjectResponse)
async def update_project(project_id: int, project_data: dict, db: Session = Depends(get_db)):
    """Update project"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    for key, value in project_data.items():
        if hasattr(project, key):
            setattr(project, key, value)
    
    db.commit()
    db.refresh(project)
    return ProjectResponse.from_orm(project)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)

