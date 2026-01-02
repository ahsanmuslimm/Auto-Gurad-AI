"""
AI Risk Engine Service - Risk classification and scoring
"""
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict, Any
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from shared.ai.risk_engine import RiskEngine, calculate_risk_score
from shared.models.finding import FindingCategory, RiskLevel

app = FastAPI(title="AI Risk Engine Service", version="1.0.0")


class ScoreRequest(BaseModel):
    findings: List[Dict[str, Any]]


class ScoredFinding(BaseModel):
    title: str
    description: str
    category: FindingCategory
    risk_level: RiskLevel
    risk_score: float
    file_path: str = None
    line_number: int = None
    rule_id: str = None
    metadata: Dict[str, Any] = None


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "risk_engine"}


@app.post("/score")
async def score_findings(request: ScoreRequest):
    """Score findings with risk engine"""
    scored_findings = []
    
    for finding in request.findings:
        # Extract finding data
        category_str = finding.get("category", "code_quality")
        try:
            category = FindingCategory(category_str)
        except ValueError:
            category = FindingCategory.CODE_QUALITY
        
        # Extract metadata
        metadata = finding.get("metadata", {})
        
        # Calculate risk score
        severity = metadata.get("severity", 0.5)
        exploitability = metadata.get("exploitability", 0.5)
        impact = metadata.get("impact", 0.5)
        prevalence = metadata.get("prevalence", 0.5)
        
        # Use CVE score if available
        if "cve_score" in metadata:
            severity = metadata["cve_score"]
            exploitability = 0.7  # CVEs are generally exploitable
        
        risk_score = calculate_risk_score(
            category=category,
            severity=severity,
            exploitability=exploitability,
            impact=impact,
            prevalence=prevalence,
            metadata=metadata
        )
        
        # Classify risk level
        risk_level = RiskEngine.classify_risk_level(risk_score)
        
        # Update finding with score
        scored_finding = finding.copy()
        scored_finding["risk_score"] = risk_score
        scored_finding["risk_level"] = risk_level.value
        
        # Update metadata
        if "metadata" not in scored_finding:
            scored_finding["metadata"] = {}
        scored_finding["metadata"]["calculated_risk_score"] = risk_score
        
        scored_findings.append(scored_finding)
    
    # Prioritize findings
    scored_findings = RiskEngine.prioritize_findings(scored_findings)
    
    # Calculate overall risk score
    overall_risk = sum(f.get("risk_score", 0) for f in scored_findings) / len(scored_findings) if scored_findings else 0.0
    
    return {
        "scored_findings": scored_findings,
        "overall_risk_score": overall_risk,
        "findings_count": len(scored_findings),
        "critical_count": sum(1 for f in scored_findings if f.get("risk_level") == "critical"),
        "high_count": sum(1 for f in scored_findings if f.get("risk_level") == "high"),
        "medium_count": sum(1 for f in scored_findings if f.get("risk_level") == "medium"),
        "low_count": sum(1 for f in scored_findings if f.get("risk_level") == "low"),
    }


@app.post("/classify")
async def classify_risk(risk_score: float):
    """Classify risk level from score"""
    risk_level = RiskEngine.classify_risk_level(risk_score)
    return {
        "risk_score": risk_score,
        "risk_level": risk_level.value
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8008)

