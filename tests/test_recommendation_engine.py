"""
Tests for Recommendation AI Engine
"""
import pytest
from shared.ai.recommendation_engine import RecommendationEngine, generate_recommendation
from shared.models.finding import FindingCategory, RiskLevel


def test_generate_recommendation():
    """Test recommendation generation"""
    finding = {
        "title": "Outdated package: flask",
        "description": "flask 1.0.0 is outdated",
        "category": FindingCategory.DEPENDENCY,
        "risk_level": RiskLevel.LOW
    }
    
    metadata = {
        "package": "flask",
        "current_version": "1.0.0",
        "recommended_version": "3.0.0"
    }
    
    recommendation = generate_recommendation(finding, metadata)
    
    assert "title" in recommendation
    assert "description" in recommendation
    assert "action_type" in recommendation
    assert recommendation["action_type"] == "upgrade"
    assert "flask" in recommendation["title"].lower()


def test_security_recommendation():
    """Test security finding recommendation"""
    finding = {
        "title": "Hardcoded secret detected",
        "description": "Password found in code",
        "category": FindingCategory.SECURITY,
        "risk_level": RiskLevel.HIGH,
        "file_path": "config.py",
        "line_number": 15
    }
    
    recommendation = generate_recommendation(finding)
    
    assert recommendation["action_type"] == "fix"
    assert "config.py" in recommendation["title"] or "config.py" in recommendation["description"]


def test_infrastructure_recommendation():
    """Test infrastructure finding recommendation"""
    finding = {
        "title": "Privileged container",
        "description": "Container runs in privileged mode",
        "category": FindingCategory.INFRASTRUCTURE,
        "risk_level": RiskLevel.HIGH
    }
    
    recommendation = generate_recommendation(finding)
    
    assert recommendation["action_type"] == "configure"
    assert "privileged" in recommendation["title"].lower() or "privileged" in recommendation["description"].lower()

