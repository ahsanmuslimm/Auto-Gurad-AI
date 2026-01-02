"""
AI Risk Engine - Classifies and scores findings based on multiple factors
"""
from typing import Dict, Any, List
from shared.models.finding import RiskLevel, FindingCategory
import math


class RiskEngine:
    """Risk scoring and classification engine"""
    
    # Risk weights for different factors
    WEIGHTS = {
        "severity": 0.4,
        "exploitability": 0.3,
        "impact": 0.2,
        "prevalence": 0.1
    }
    
    # Category-based risk multipliers
    CATEGORY_MULTIPLIERS = {
        FindingCategory.SECURITY: 1.5,
        FindingCategory.DEPENDENCY: 1.2,
        FindingCategory.INFRASTRUCTURE: 1.3,
        FindingCategory.CODE_QUALITY: 0.8,
        FindingCategory.CONFIGURATION: 1.0
    }
    
    @staticmethod
    def calculate_risk_score(
        category: FindingCategory,
        severity: float = 0.5,
        exploitability: float = 0.5,
        impact: float = 0.5,
        prevalence: float = 0.5,
        metadata: Dict[str, Any] = None
    ) -> float:
        """
        Calculate risk score (0.0 - 1.0)
        
        Args:
            category: Finding category
            severity: Severity score (0.0 - 1.0)
            exploitability: Exploitability score (0.0 - 1.0)
            impact: Impact score (0.0 - 1.0)
            prevalence: How common this issue is (0.0 - 1.0)
            metadata: Additional metadata that might affect scoring
            
        Returns:
            Risk score between 0.0 and 1.0
        """
        weights = RiskEngine.WEIGHTS
        category_mult = RiskEngine.CATEGORY_MULTIPLIERS.get(category, 1.0)
        
        # Base score calculation
        base_score = (
            weights["severity"] * severity +
            weights["exploitability"] * exploitability +
            weights["impact"] * impact +
            weights["prevalence"] * prevalence
        )
        
        # Apply category multiplier
        score = base_score * category_mult
        
        # Adjust based on metadata
        if metadata:
            # CVE score adjustment
            if "cve_score" in metadata:
                cve_score = metadata["cve_score"]
                score = max(score, cve_score * 0.8)  # CVE scores are authoritative
            
            # Age adjustment (older issues might be less critical if not exploited)
            if "age_days" in metadata:
                age = metadata["age_days"]
                if age > 365:
                    score *= 0.9  # Slight reduction for very old issues
        
        # Normalize to 0.0 - 1.0
        return min(1.0, max(0.0, score))
    
    @staticmethod
    def classify_risk_level(score: float) -> RiskLevel:
        """
        Classify risk level based on score
        
        Args:
            score: Risk score (0.0 - 1.0)
            
        Returns:
            RiskLevel enum value
        """
        if score >= 0.8:
            return RiskLevel.CRITICAL
        elif score >= 0.6:
            return RiskLevel.HIGH
        elif score >= 0.4:
            return RiskLevel.MEDIUM
        elif score >= 0.2:
            return RiskLevel.LOW
        else:
            return RiskLevel.INFO
    
    @staticmethod
    def prioritize_findings(findings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Prioritize findings by risk score
        
        Args:
            findings: List of finding dictionaries with risk_score field
            
        Returns:
            Sorted list of findings (highest risk first)
        """
        return sorted(
            findings,
            key=lambda x: x.get("risk_score", 0.0),
            reverse=True
        )


def calculate_risk_score(
    category: FindingCategory,
    severity: float = 0.5,
    exploitability: float = 0.5,
    impact: float = 0.5,
    prevalence: float = 0.5,
    metadata: Dict[str, Any] = None
) -> float:
    """Convenience function for risk score calculation"""
    return RiskEngine.calculate_risk_score(
        category, severity, exploitability, impact, prevalence, metadata
    )

