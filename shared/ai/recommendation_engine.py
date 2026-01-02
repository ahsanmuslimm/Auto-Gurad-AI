"""
Recommendation AI - Generates actionable recommendations for findings
"""
from typing import Dict, Any, List, Optional
from shared.models.finding import FindingCategory, RiskLevel


class RecommendationEngine:
    """Generates recommendations based on findings"""
    
    # Template recommendations by category and type
    RECOMMENDATION_TEMPLATES = {
        FindingCategory.DEPENDENCY: {
            "outdated": {
                "action_type": "upgrade",
                "template": "Upgrade {package} from {current_version} to {recommended_version}",
                "description_template": "The package {package} is outdated. Version {recommended_version} includes security fixes and improvements."
            },
            "vulnerable": {
                "action_type": "upgrade",
                "template": "Upgrade {package} to {recommended_version} to fix CVE-{cve_id}",
                "description_template": "CVE-{cve_id}: {description}. Upgrade to {recommended_version} or later to resolve."
            },
            "end_of_life": {
                "action_type": "upgrade",
                "template": "Replace {package} (EOL) with {recommended_version}",
                "description_template": "{package} has reached end-of-life and no longer receives security updates."
            }
        },
        FindingCategory.SECURITY: {
            "hardcoded_secret": {
                "action_type": "fix",
                "template": "Remove hardcoded secret from {file_path}:{line_number}",
                "description_template": "Hardcoded secrets should be moved to environment variables or secret management systems."
            },
            "unsafe_function": {
                "action_type": "fix",
                "template": "Replace unsafe function {function_name} in {file_path}",
                "description_template": "The function {function_name} is unsafe and may lead to security vulnerabilities."
            },
            "deprecated_api": {
                "action_type": "fix",
                "template": "Update deprecated API usage in {file_path}:{line_number}",
                "description_template": "The API used here is deprecated and may be removed in future versions."
            }
        },
        FindingCategory.INFRASTRUCTURE: {
            "insecure_port": {
                "action_type": "configure",
                "template": "Change insecure port {port} to use secure protocol",
                "description_template": "Port {port} is exposed without encryption. Use TLS/SSL."
            },
            "privileged_container": {
                "action_type": "configure",
                "template": "Remove privileged mode from container",
                "description_template": "Privileged containers have elevated access and pose security risks."
            },
            "missing_encryption": {
                "action_type": "configure",
                "template": "Enable encryption at rest for {resource}",
                "description_template": "Enable encryption to protect data at rest."
            }
        }
    }
    
    @staticmethod
    def generate_recommendation(
        finding: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate recommendation for a finding
        
        Args:
            finding: Finding dictionary with category, title, description, etc.
            metadata: Additional metadata (package versions, CVE info, etc.)
            
        Returns:
            Recommendation dictionary
        """
        category = finding.get("category")
        title = finding.get("title", "")
        risk_level = finding.get("risk_level", RiskLevel.MEDIUM)
        
        # Determine recommendation type from title/description
        rec_type = RecommendationEngine._infer_recommendation_type(category, title, finding.get("description", ""))
        
        # Get template
        template = RecommendationEngine._get_template(category, rec_type)
        
        if not template:
            # Fallback generic recommendation
            return {
                "title": f"Address {title}",
                "description": finding.get("description", ""),
                "action_type": "fix",
                "priority": risk_level,
                "estimated_effort": RecommendationEngine._estimate_effort(risk_level),
                "metadata": metadata or {}
            }
        
        # Fill template
        template_vars = metadata or {}
        template_vars.update({
            "file_path": finding.get("file_path", ""),
            "line_number": finding.get("line_number"),
            "package": metadata.get("package", "") if metadata else "",
            "current_version": metadata.get("current_version", "") if metadata else "",
            "recommended_version": metadata.get("recommended_version", "") if metadata else "",
            "cve_id": metadata.get("cve_id", "") if metadata else "",
            "function_name": metadata.get("function_name", "") if metadata else "",
            "port": metadata.get("port", "") if metadata else "",
            "resource": metadata.get("resource", "") if metadata else "",
        }
        )
        
        title = RecommendationEngine._fill_template(template["template"], template_vars)
        description = RecommendationEngine._fill_template(
            template.get("description_template", template["template"]),
            template_vars
        )
        
        return {
            "title": title,
            "description": description,
            "action_type": template["action_type"],
            "priority": risk_level,
            "estimated_effort": RecommendationEngine._estimate_effort(risk_level),
            "metadata": metadata or {}
        }
    
    @staticmethod
    def _infer_recommendation_type(category: FindingCategory, title: str, description: str) -> str:
        """Infer recommendation type from finding details"""
        text = (title + " " + description).lower()
        
        if category == FindingCategory.DEPENDENCY:
            if "cve" in text or "vulnerability" in text:
                return "vulnerable"
            elif "outdated" in text or "old" in text:
                return "outdated"
            elif "eol" in text or "end of life" in text:
                return "end_of_life"
        
        elif category == FindingCategory.SECURITY:
            if "secret" in text or "password" in text or "key" in text:
                return "hardcoded_secret"
            elif "unsafe" in text or "dangerous" in text:
                return "unsafe_function"
            elif "deprecated" in text:
                return "deprecated_api"
        
        elif category == FindingCategory.INFRASTRUCTURE:
            if "port" in text:
                return "insecure_port"
            elif "privileged" in text:
                return "privileged_container"
            elif "encryption" in text:
                return "missing_encryption"
        
        return "generic"
    
    @staticmethod
    def _get_template(category: FindingCategory, rec_type: str) -> Optional[Dict[str, Any]]:
        """Get recommendation template"""
        templates = RecommendationEngine.RECOMMENDATION_TEMPLATES.get(category, {})
        return templates.get(rec_type)
    
    @staticmethod
    def _fill_template(template: str, variables: Dict[str, Any]) -> str:
        """Fill template with variables"""
        try:
            return template.format(**variables)
        except KeyError:
            # If variable missing, return template as-is
            return template
    
    @staticmethod
    def _estimate_effort(risk_level: RiskLevel) -> str:
        """Estimate effort based on risk level"""
        if risk_level in [RiskLevel.CRITICAL, RiskLevel.HIGH]:
            return "medium"  # High priority issues need attention
        elif risk_level == RiskLevel.MEDIUM:
            return "low"
        else:
            return "low"


def generate_recommendation(
    finding: Dict[str, Any],
    metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Convenience function for recommendation generation"""
    return RecommendationEngine.generate_recommendation(finding, metadata)

