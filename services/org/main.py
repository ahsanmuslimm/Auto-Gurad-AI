"""
Organization/Tenant Service - Multi-tenant organization management
"""
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from pydantic import BaseModel
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from shared.database.connection import get_db, Base, engine
from shared.database.base import TimestampMixin

app = FastAPI(title="Organization Service", version="1.0.0")


# Database Models
class Organization(Base, TimestampMixin):
    __tablename__ = "organizations"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    slug = Column(String, unique=True, index=True, nullable=False)
    description = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)


# Pydantic Models
class OrganizationCreate(BaseModel):
    name: str
    slug: str
    description: str = None


class OrganizationResponse(BaseModel):
    id: int
    name: str
    slug: str
    description: str = None
    is_active: bool

    class Config:
        from_attributes = True


# Initialize database
Base.metadata.create_all(bind=engine)


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "org"}


@app.get("/organizations")
async def list_organizations(db: Session = Depends(get_db)):
    """List organizations"""
    orgs = db.query(Organization).filter(Organization.is_active == True).all()
    return [OrganizationResponse.from_orm(org) for org in orgs]


@app.post("/organizations", response_model=OrganizationResponse)
async def create_organization(org_data: OrganizationCreate, db: Session = Depends(get_db)):
    """Create organization"""
    # Check if slug exists
    existing = db.query(Organization).filter(Organization.slug == org_data.slug).first()
    if existing:
        raise HTTPException(status_code=400, detail="Organization slug already exists")
    
    org = Organization(**org_data.dict())
    db.add(org)
    db.commit()
    db.refresh(org)
    
    return OrganizationResponse.from_orm(org)


@app.get("/organizations/{org_id}", response_model=OrganizationResponse)
async def get_organization(org_id: int, db: Session = Depends(get_db)):
    """Get organization"""
    org = db.query(Organization).filter(Organization.id == org_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return OrganizationResponse.from_orm(org)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)

