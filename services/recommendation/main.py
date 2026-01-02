"""
Recommendation AI Service - Automated fix suggestions
"""
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from shared.ai.recommendation_engine import RecommendationEngine, generate_recommendation

app = FastAPI(title="Recommendation AI Service", version="1.0.0")


class RecommendationRequest(BaseModel):
    finding: Dict[str, Any]
    metadata: Optional[Dict[str, Any]] = None


class RecommendationsRequest(BaseModel):
    findings: List[Dict[str, Any]]


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "recommendation"}


@app.post("/generate")
async def generate_recommendation_for_finding(request: RecommendationRequest):
    """Generate recommendation for a single finding"""
    recommendation = generate_recommendation(
        finding=request.finding,
        metadata=request.metadata
    )
    
    return {
        "finding_id": request.finding.get("id"),
        "recommendation": recommendation
    }


@app.post("/generate-batch")
async def generate_recommendations_batch(request: RecommendationsRequest):
    """Generate recommendations for multiple findings"""
    recommendations = []
    
    for finding in request.findings:
        recommendation = generate_recommendation(
            finding=finding,
            metadata=finding.get("metadata")
        )
        recommendations.append({
            "finding_id": finding.get("id"),
            "recommendation": recommendation
        })
    
    return {
        "recommendations": recommendations,
        "count": len(recommendations)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8009)

