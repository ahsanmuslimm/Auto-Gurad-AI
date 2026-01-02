"""
Infrastructure Analysis Service - IaC and container analysis
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import yaml
import re
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from shared.models.finding import FindingCategory, RiskLevel

app = FastAPI(title="Infrastructure Analysis Service", version="1.0.0")


class ScanRequest(BaseModel):
    project_id: int
    repository_url: Optional[str] = None
    config_path: Optional[str] = None


# Security rules for infrastructure
INFRA_RULES = {
    "insecure_port": {
        "pattern": r'port:\s*(\d+)',
        "insecure_ports": [80, 8080, 3306, 5432, 6379],
        "risk": RiskLevel.MEDIUM,
        "category": FindingCategory.INFRASTRUCTURE
    },
    "privileged_container": {
        "patterns": [
            r'privileged:\s*true',
            r'securityContext:\s*\{[^}]*privileged:\s*true',
        ],
        "risk": RiskLevel.HIGH,
        "category": FindingCategory.INFRASTRUCTURE
    },
    "missing_encryption": {
        "patterns": [
            r'encryption:\s*false',
            r'encrypted:\s*false',
        ],
        "risk": RiskLevel.MEDIUM,
        "category": FindingCategory.INFRASTRUCTURE
    },
    "root_user": {
        "patterns": [
            r'USER\s+root',
            r'runAsUser:\s*0',
        ],
        "risk": RiskLevel.MEDIUM,
        "category": FindingCategory.INFRASTRUCTURE
    },
    "exposed_secrets": {
        "patterns": [
            r'password\s*=\s*["\']([^"\']+)["\']',
            r'secret\s*=\s*["\']([^"\']+)["\']',
        ],
        "risk": RiskLevel.HIGH,
        "category": FindingCategory.SECURITY
    }
}


def analyze_dockerfile(content: str, file_path: str = "Dockerfile") -> List[Dict[str, Any]]:
    """Analyze Dockerfile"""
    findings = []
    lines = content.split('\n')
    
    for line_num, line in enumerate(lines, 1):
        # Check for root user
        if re.search(r'USER\s+root', line, re.IGNORECASE):
            findings.append({
                "title": "Container runs as root user",
                "description": "Running containers as root poses security risks",
                "category": FindingCategory.INFRASTRUCTURE,
                "risk_level": RiskLevel.MEDIUM,
                "file_path": file_path,
                "line_number": line_num,
                "rule_id": "root_user",
                "metadata": {}
            })
        
        # Check for exposed secrets
        for pattern in INFRA_RULES["exposed_secrets"]["patterns"]:
            if re.search(pattern, line, re.IGNORECASE):
                findings.append({
                    "title": "Hardcoded secret in Dockerfile",
                    "description": "Secrets should not be hardcoded in Dockerfiles",
                    "category": FindingCategory.SECURITY,
                    "risk_level": RiskLevel.HIGH,
                    "file_path": file_path,
                    "line_number": line_num,
                    "rule_id": "exposed_secrets",
                    "metadata": {}
                })
                break
    
    return findings


def analyze_kubernetes_yaml(content: str, file_path: str) -> List[Dict[str, Any]]:
    """Analyze Kubernetes YAML"""
    findings = []
    
    try:
        docs = yaml.safe_load_all(content)
        for doc in docs:
            if not doc:
                continue
            
            # Check for privileged containers
            if doc.get("kind") == "Deployment" or doc.get("kind") == "Pod":
                spec = doc.get("spec", {})
                containers = spec.get("containers", [])
                
                for container in containers:
                    security_context = container.get("securityContext", {})
                    if security_context.get("privileged") is True:
                        findings.append({
                            "title": "Privileged container detected",
                            "description": "Privileged containers have elevated access",
                            "category": FindingCategory.INFRASTRUCTURE,
                            "risk_level": RiskLevel.HIGH,
                            "file_path": file_path,
                            "rule_id": "privileged_container",
                            "metadata": {"container": container.get("name", "unknown")}
                        })
                    
                    # Check for root user
                    if security_context.get("runAsUser") == 0:
                        findings.append({
                            "title": "Container runs as root user",
                            "description": "Running containers as root poses security risks",
                            "category": FindingCategory.INFRASTRUCTURE,
                            "risk_level": RiskLevel.MEDIUM,
                            "file_path": file_path,
                            "rule_id": "root_user",
                            "metadata": {"container": container.get("name", "unknown")}
                        })
            
            # Check for exposed ports
            if "ports" in str(doc):
                port_matches = re.findall(r'port:\s*(\d+)', str(doc))
                for port in port_matches:
                    port_num = int(port)
                    if port_num in INFRA_RULES["insecure_port"]["insecure_ports"]:
                        findings.append({
                            "title": f"Insecure port {port_num} exposed",
                            "description": f"Port {port_num} should use secure protocol",
                            "category": FindingCategory.INFRASTRUCTURE,
                            "risk_level": RiskLevel.MEDIUM,
                            "file_path": file_path,
                            "rule_id": "insecure_port",
                            "metadata": {"port": port_num}
                        })
    
    except yaml.YAMLError:
        # Invalid YAML, skip
        pass
    
    return findings


def analyze_terraform(content: str, file_path: str) -> List[Dict[str, Any]]:
    """Analyze Terraform files"""
    findings = []
    
    # Check for exposed secrets
    for pattern in INFRA_RULES["exposed_secrets"]["patterns"]:
        matches = re.finditer(pattern, content, re.IGNORECASE)
        for match in matches:
            line_num = content[:match.start()].count('\n') + 1
            findings.append({
                "title": "Hardcoded secret in Terraform",
                "description": "Secrets should use variables or secret management",
                "category": FindingCategory.SECURITY,
                "risk_level": RiskLevel.HIGH,
                "file_path": file_path,
                "line_number": line_num,
                "rule_id": "exposed_secrets",
                "metadata": {}
            })
    
    return findings


def scan_directory(directory: str) -> List[Dict[str, Any]]:
    """Scan directory for infrastructure files"""
    findings = []
    
    if not os.path.exists(directory):
        return findings
    
    for root, dirs, files in os.walk(directory):
        dirs[:] = [d for d in dirs if d not in {'.git', '__pycache__', 'node_modules'}]
        
        for file in files:
            file_path = os.path.join(root, file)
            
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    
                    if file == "Dockerfile" or file.endswith(".dockerfile"):
                        findings.extend(analyze_dockerfile(content, file_path))
                    elif file.endswith(('.yaml', '.yml')) and ('k8s' in root or 'kubernetes' in root):
                        findings.extend(analyze_kubernetes_yaml(content, file_path))
                    elif file.endswith('.tf'):
                        findings.extend(analyze_terraform(content, file_path))
            except Exception:
                continue
    
    return findings


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "infrastructure"}


@app.post("/scan")
async def scan_infrastructure(request: ScanRequest):
    """Scan infrastructure configurations"""
    findings = []
    
    # If config_path provided, scan it
    if request.config_path:
        if os.path.isdir(request.config_path):
            findings = scan_directory(request.config_path)
        elif os.path.isfile(request.config_path):
            with open(request.config_path, 'r') as f:
                content = f.read()
                if "Dockerfile" in request.config_path:
                    findings = analyze_dockerfile(content, request.config_path)
                elif request.config_path.endswith(('.yaml', '.yml')):
                    findings = analyze_kubernetes_yaml(content, request.config_path)
                elif request.config_path.endswith('.tf'):
                    findings = analyze_terraform(content, request.config_path)
    
    # If repository_url provided, simulate scanning
    elif request.repository_url:
        # Simulate findings for demo
        findings = [
            {
                "title": "Privileged container detected",
                "description": "Privileged containers have elevated access",
                "category": FindingCategory.INFRASTRUCTURE,
                "risk_level": RiskLevel.HIGH,
                "file_path": "k8s/deployment.yaml",
                "rule_id": "privileged_container",
                "metadata": {}
            },
            {
                "title": "Container runs as root user",
                "description": "Running containers as root poses security risks",
                "category": FindingCategory.INFRASTRUCTURE,
                "risk_level": RiskLevel.MEDIUM,
                "file_path": "Dockerfile",
                "rule_id": "root_user",
                "metadata": {}
            }
        ]
    
    return {
        "project_id": request.project_id,
        "findings": findings,
        "findings_count": len(findings)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8007)

