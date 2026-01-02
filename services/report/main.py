"""
Report & Audit Service - Report generation and audit trails
"""
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Float
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from shared.database.connection import get_db, Base, engine
from shared.database.base import TimestampMixin

app = FastAPI(title="Report & Audit Service", version="1.0.0")


# Database Models
class Report(Base, TimestampMixin):
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("scans.id"), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    report_type = Column(String, default="scan_report")
    risk_score = Column(Float, nullable=True)
    findings_summary = Column(JSON, nullable=True)
    recommendations_summary = Column(JSON, nullable=True)
    generated_at = Column(DateTime, default=datetime.utcnow)


# Pydantic Models
class ReportCreate(BaseModel):
    scan_id: int
    project_id: int
    findings: List[Dict[str, Any]]
    risk_score: Optional[float] = None


class ReportResponse(BaseModel):
    id: int
    scan_id: int
    project_id: int
    report_type: str
    risk_score: Optional[float] = None
    findings_summary: Optional[Dict[str, Any]] = None
    recommendations_summary: Optional[Dict[str, Any]] = None
    generated_at: str

    class Config:
        from_attributes = True


# Initialize database
Base.metadata.create_all(bind=engine)


def generate_findings_summary(findings: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Generate summary of findings"""
    summary = {
        "total": len(findings),
        "by_category": {},
        "by_risk_level": {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
            "info": 0
        },
        "by_rule": {}
    }
    
    for finding in findings:
        category = finding.get("category", "unknown")
        risk_level = finding.get("risk_level", "info")
        rule_id = finding.get("rule_id", "unknown")
        
        summary["by_category"][category] = summary["by_category"].get(category, 0) + 1
        summary["by_risk_level"][risk_level] = summary["by_risk_level"].get(risk_level, 0) + 1
        summary["by_rule"][rule_id] = summary["by_rule"].get(rule_id, 0) + 1
    
    return summary


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "report"}


@app.post("/generate")
async def generate_report(request: ReportCreate, db: Session = Depends(get_db)):
    """Generate report for scan"""
    findings_summary = generate_findings_summary(request.findings)
    
    # Calculate risk score if not provided
    risk_score = request.risk_score
    if risk_score is None:
        risk_scores = [f.get("risk_score", 0) for f in request.findings if "risk_score" in f]
        risk_score = sum(risk_scores) / len(risk_scores) if risk_scores else 0.0
    
    # Create report
    report = Report(
        scan_id=request.scan_id,
        project_id=request.project_id,
        risk_score=risk_score,
        findings_summary=findings_summary,
        report_type="scan_report"
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    
    return ReportResponse(
        id=report.id,
        scan_id=report.scan_id,
        project_id=report.project_id,
        report_type=report.report_type,
        risk_score=report.risk_score,
        findings_summary=report.findings_summary,
        recommendations_summary=report.recommendations_summary,
        generated_at=report.generated_at.isoformat() if report.generated_at else None
    )


@app.get("/projects/{project_id}/reports")
async def get_reports(project_id: int, limit: int = 10, db: Session = Depends(get_db)):
    """Get reports for project"""
    reports = db.query(Report).filter(
        Report.project_id == project_id
    ).order_by(Report.generated_at.desc()).limit(limit).all()
    
    return [
        ReportResponse(
            id=report.id,
            scan_id=report.scan_id,
            project_id=report.project_id,
            report_type=report.report_type,
            risk_score=report.risk_score,
            findings_summary=report.findings_summary,
            recommendations_summary=report.recommendations_summary,
            generated_at=report.generated_at.isoformat() if report.generated_at else None
        )
        for report in reports
    ]


@app.get("/reports/{report_id}")
async def get_report(report_id: int, db: Session = Depends(get_db)):
    """Get specific report"""
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    return ReportResponse(
        id=report.id,
        scan_id=report.scan_id,
        project_id=report.project_id,
        report_type=report.report_type,
        risk_score=report.risk_score,
        findings_summary=report.findings_summary,
        recommendations_summary=report.recommendations_summary,
        generated_at=report.generated_at.isoformat() if report.generated_at else None
    )


@app.get("/projects/{project_id}/summary")
async def get_project_summary(project_id: int, db: Session = Depends(get_db)):
    """Get project summary with trend analysis"""
    reports = db.query(Report).filter(
        Report.project_id == project_id
    ).order_by(Report.generated_at.desc()).limit(10).all()
    
    if not reports:
        return {
            "project_id": project_id,
            "total_reports": 0,
            "latest_risk_score": None,
            "trend": "no_data"
        }
    
    risk_scores = [r.risk_score for r in reports if r.risk_score is not None]
    latest_risk = risk_scores[0] if risk_scores else None
    
    # Calculate trend
    if len(risk_scores) >= 2:
        trend = "improving" if risk_scores[0] < risk_scores[-1] else "worsening" if risk_scores[0] > risk_scores[-1] else "stable"
    else:
        trend = "stable"
    
    return {
        "project_id": project_id,
        "total_reports": len(reports),
        "latest_risk_score": latest_risk,
        "average_risk_score": sum(risk_scores) / len(risk_scores) if risk_scores else None,
        "trend": trend,
        "recent_reports": [
            {
                "id": r.id,
                "scan_id": r.scan_id,
                "risk_score": r.risk_score,
                "generated_at": r.generated_at.isoformat() if r.generated_at else None
            }
            for r in reports[:5]
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8010)

