"""
Scan Orchestrator - Autonomous engine that schedules and coordinates scans
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import Column, Integer, String, Enum, DateTime, ForeignKey, JSON
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import httpx
import sys
import os
import asyncio

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from shared.database.connection import get_db, Base, engine
from shared.database.base import TimestampMixin
from shared.models.scan import ScanStatus, ScanType

app = FastAPI(title="Scan Orchestrator", version="1.0.0")

# Service URLs
CODE_ANALYSIS_URL = os.getenv("CODE_ANALYSIS_SERVICE_URL", "http://localhost:8005")
DEPENDENCY_SERVICE_URL = os.getenv("DEPENDENCY_SERVICE_URL", "http://localhost:8006")
INFRASTRUCTURE_SERVICE_URL = os.getenv("INFRASTRUCTURE_SERVICE_URL", "http://localhost:8007")
RISK_ENGINE_URL = os.getenv("RISK_ENGINE_SERVICE_URL", "http://localhost:8008")
REPORT_SERVICE_URL = os.getenv("REPORT_SERVICE_URL", "http://localhost:8010")

# Scheduler
scheduler = AsyncIOScheduler()


# Database Models
class Scan(Base, TimestampMixin):
    __tablename__ = "scans"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    scan_type = Column(Enum(ScanType), nullable=False)
    status = Column(Enum(ScanStatus), default=ScanStatus.PENDING)
    triggered_by = Column(String, default="system")
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(String, nullable=True)
    metadata = Column(JSON, nullable=True)


class Project(Base, TimestampMixin):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    repository_url = Column(String, nullable=True)
    repository_branch = Column(String, default="main")
    scan_enabled = Column(String, default=True)
    scan_schedule = Column(String, nullable=True)  # Cron expression
    last_scan_at = Column(DateTime, nullable=True)


# Initialize database
Base.metadata.create_all(bind=engine)


async def run_scan(scan_id: int, project_id: int, scan_type: ScanType):
    """Execute a scan"""
    # Note: Using sync DB for simplicity. In production, use async DB sessions
    from shared.database.connection import SessionLocal
    db = SessionLocal()
    try:
        scan = db.query(Scan).filter(Scan.id == scan_id).first()
        if not scan:
            return
        
        # Update status
        scan.status = ScanStatus.RUNNING
        scan.started_at = datetime.utcnow()
        db.commit()
        
        # Get project
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise Exception("Project not found")
        
        findings = []
        
        # Run appropriate scanner
        if scan_type in [ScanType.CODE_ANALYSIS, ScanType.FULL]:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{CODE_ANALYSIS_URL}/scan",
                    json={"project_id": project_id, "repository_url": project.repository_url}
                )
                if response.status_code == 200:
                    findings.extend(response.json().get("findings", []))
        
        if scan_type in [ScanType.DEPENDENCY, ScanType.FULL]:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{DEPENDENCY_SERVICE_URL}/scan",
                    json={"project_id": project_id, "repository_url": project.repository_url}
                )
                if response.status_code == 200:
                    findings.extend(response.json().get("findings", []))
        
        if scan_type in [ScanType.INFRASTRUCTURE, ScanType.FULL]:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{INFRASTRUCTURE_SERVICE_URL}/scan",
                    json={"project_id": project_id, "repository_url": project.repository_url}
                )
                if response.status_code == 200:
                    findings.extend(response.json().get("findings", []))
        
        # Score findings with risk engine
        if findings:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{RISK_ENGINE_URL}/score",
                    json={"findings": findings}
                )
                if response.status_code == 200:
                    findings = response.json().get("scored_findings", findings)
        
        # Update scan
        scan.status = ScanStatus.COMPLETED
        scan.completed_at = datetime.utcnow()
        scan.metadata = {"findings_count": len(findings), "findings": findings}
        db.commit()
        
        # Update project last scan
        project.last_scan_at = datetime.utcnow()
        db.commit()
        
        # Generate report
        async with httpx.AsyncClient() as client:
            await client.post(
                f"{REPORT_SERVICE_URL}/generate",
                json={"scan_id": scan_id, "project_id": project_id, "findings": findings}
            )
        
    except Exception as e:
        scan.status = ScanStatus.FAILED
        scan.error_message = str(e)
        db.commit()
    finally:
        db.close()


def schedule_project_scans():
    """Schedule scans for all enabled projects"""
    from shared.database.connection import SessionLocal
    db = SessionLocal()
    try:
        projects = db.query(Project).filter(Project.scan_enabled == True).all()
        for project in projects:
            if project.scan_schedule:
                # Parse cron and schedule
                # For now, schedule daily at midnight if no schedule specified
                trigger = CronTrigger.from_crontab(project.scan_schedule)
                scheduler.add_job(
                    trigger_scan_job,
                    trigger=trigger,
                    args=[project.id],
                    id=f"project_{project.id}",
                    replace_existing=True
                )
    finally:
        db.close()


async def trigger_scan_job(project_id: int):
    """Background job to trigger scan"""
    from shared.database.connection import SessionLocal
    db = SessionLocal()
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project or not project.scan_enabled:
            return
        
        # Create scan
        scan = Scan(
            project_id=project_id,
            scan_type=ScanType.FULL,
            triggered_by="scheduler"
        )
        db.add(scan)
        db.commit()
        db.refresh(scan)
        
        # Run scan
        await run_scan(scan.id, project_id, ScanType.FULL)
    finally:
        db.close()


@app.on_event("startup")
async def startup_event():
    """Startup: initialize scheduler"""
    scheduler.start()
    # Schedule existing projects
    schedule_project_scans()


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown: stop scheduler"""
    scheduler.shutdown()


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "orchestrator"}


@app.post("/projects/{project_id}/scans")
async def trigger_scan(project_id: int, background_tasks: BackgroundTasks, scan_type: ScanType = ScanType.FULL):
    """Trigger scan for project"""
    db = next(get_db())
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Create scan
        scan = Scan(
            project_id=project_id,
            scan_type=scan_type,
            triggered_by="user"
        )
        db.add(scan)
        db.commit()
        db.refresh(scan)
        
        # Run scan in background
        background_tasks.add_task(run_scan, scan.id, project_id, scan_type)
        
        return {
            "scan_id": scan.id,
            "status": scan.status,
            "scan_type": scan.scan_type
        }
    finally:
        db.close()


@app.get("/projects/{project_id}/scans")
async def list_scans(project_id: int):
    """List scans for project"""
    db = next(get_db())
    try:
        scans = db.query(Scan).filter(Scan.project_id == project_id).order_by(Scan.created_at.desc()).limit(50).all()
        return [
            {
                "id": scan.id,
                "scan_type": scan.scan_type,
                "status": scan.status,
                "started_at": scan.started_at.isoformat() if scan.started_at else None,
                "completed_at": scan.completed_at.isoformat() if scan.completed_at else None,
                "findings_count": scan.metadata.get("findings_count", 0) if scan.metadata else 0
            }
            for scan in scans
        ]
    finally:
        db.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)

