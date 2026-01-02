"""
Tests for AI Risk Engine
"""
import pytest
from shared.ai.risk_engine import RiskEngine, calculate_risk_score
from shared.models.finding import FindingCategory, RiskLevel


def test_calculate_risk_score():
    """Test risk score calculation"""
    score = calculate_risk_score(
        category=FindingCategory.SECURITY,
        severity=0.8,
        exploitability=0.7,
        impact=0.9,
        prevalence=0.5
    )
    
    assert 0.0 <= score <= 1.0
    assert score > 0.5  # Should be high given inputs


def test_classify_risk_level():
    """Test risk level classification"""
    assert RiskEngine.classify_risk_level(0.9) == RiskLevel.CRITICAL
    assert RiskEngine.classify_risk_level(0.7) == RiskLevel.HIGH
    assert RiskEngine.classify_risk_level(0.5) == RiskLevel.MEDIUM
    assert RiskEngine.classify_risk_level(0.3) == RiskLevel.LOW
    assert RiskEngine.classify_risk_level(0.1) == RiskLevel.INFO


def test_prioritize_findings():
    """Test finding prioritization"""
    findings = [
        {"risk_score": 0.3, "title": "Low risk"},
        {"risk_score": 0.9, "title": "Critical risk"},
        {"risk_score": 0.6, "title": "High risk"},
    ]
    
    prioritized = RiskEngine.prioritize_findings(findings)
    
    assert prioritized[0]["risk_score"] == 0.9
    assert prioritized[-1]["risk_score"] == 0.3


def test_cve_score_adjustment():
    """Test CVE score adjustment in risk calculation"""
    score_with_cve = calculate_risk_score(
        category=FindingCategory.DEPENDENCY,
        severity=0.5,
        exploitability=0.5,
        impact=0.5,
        prevalence=0.5,
        metadata={"cve_score": 0.9}
    )
    
    score_without_cve = calculate_risk_score(
        category=FindingCategory.DEPENDENCY,
        severity=0.5,
        exploitability=0.5,
        impact=0.5,
        prevalence=0.5
    )
    
    assert score_with_cve > score_without_cve

