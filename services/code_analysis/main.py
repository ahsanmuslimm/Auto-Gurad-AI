"""
Code Analysis Service - Static code analysis
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import re
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from shared.models.finding import FindingCategory, RiskLevel

app = FastAPI(title="Code Analysis Service", version="1.0.0")


class ScanRequest(BaseModel):
    project_id: int
    repository_url: Optional[str] = None
    code_path: Optional[str] = None


class FindingResponse(BaseModel):
    title: str
    description: str
    category: FindingCategory
    risk_level: RiskLevel
    file_path: Optional[str] = None
    line_number: Optional[int] = None
    rule_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


# Security patterns to detect
SECURITY_PATTERNS = {
    "hardcoded_secret": {
        "patterns": [
            r'password\s*=\s*["\']([^"\']+)["\']',
            r'api_key\s*=\s*["\']([^"\']+)["\']',
            r'secret\s*=\s*["\']([^"\']+)["\']',
            r'aws_secret_access_key\s*=\s*["\']([^"\']+)["\']',
        ],
        "risk": RiskLevel.HIGH,
        "category": FindingCategory.SECURITY
    },
    "sql_injection": {
        "patterns": [
            r'execute\s*\(\s*["\'].*%[sd].*["\']',
            r'query\s*\(\s*["\'].*\+.*["\']',
        ],
        "risk": RiskLevel.HIGH,
        "category": FindingCategory.SECURITY
    },
    "unsafe_eval": {
        "patterns": [
            r'eval\s*\(',
            r'exec\s*\(',
        ],
        "risk": RiskLevel.MEDIUM,
        "category": FindingCategory.SECURITY
    },
    "deprecated_import": {
        "patterns": [
            r'from\s+urllib\s+import',
            r'import\s+urllib2',
        ],
        "risk": RiskLevel.LOW,
        "category": FindingCategory.CODE_QUALITY
    }
}


def analyze_code_file(file_path: str, content: str) -> List[Dict[str, Any]]:
    """Analyze a single code file"""
    findings = []
    
    lines = content.split('\n')
    for line_num, line in enumerate(lines, 1):
        for rule_name, rule_config in SECURITY_PATTERNS.items():
            for pattern in rule_config["patterns"]:
                if re.search(pattern, line, re.IGNORECASE):
                    findings.append({
                        "title": f"Potential {rule_name.replace('_', ' ').title()}",
                        "description": f"Found suspicious pattern in {file_path}",
                        "category": rule_config["category"],
                        "risk_level": rule_config["risk"],
                        "file_path": file_path,
                        "line_number": line_num,
                        "rule_id": rule_name,
                        "metadata": {
                            "pattern": pattern,
                            "line_content": line.strip()
                        }
                    })
                    break
    
    return findings


def scan_directory(directory: str) -> List[Dict[str, Any]]:
    """Scan directory for code files"""
    findings = []
    code_extensions = {'.py', '.js', '.java', '.ts', '.go', '.rs'}
    
    if not os.path.exists(directory):
        return findings
    
    for root, dirs, files in os.walk(directory):
        # Skip common directories
        dirs[:] = [d for d in dirs if d not in {'.git', '__pycache__', 'node_modules', '.venv', 'venv'}]
        
        for file in files:
            if any(file.endswith(ext) for ext in code_extensions):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        file_findings = analyze_code_file(file_path, content)
                        findings.extend(file_findings)
                except Exception as e:
                    # Skip files that can't be read
                    continue
    
    return findings


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "code_analysis"}


@app.post("/scan")
async def scan_code(request: ScanRequest):
    """Scan code for issues"""
    findings = []
    
    # If code_path provided, scan it
    if request.code_path:
        findings = scan_directory(request.code_path)
    
    # If repository_url provided, clone and scan (simplified - in production, use proper git handling)
    elif request.repository_url:
        # For demo purposes, we'll simulate findings
        # In production, clone repo and scan
        findings = [
            {
                "title": "Hardcoded Secret Detected",
                "description": "Potential hardcoded password or API key found",
                "category": FindingCategory.SECURITY,
                "risk_level": RiskLevel.HIGH,
                "file_path": "config.py",
                "line_number": 15,
                "rule_id": "hardcoded_secret",
                "metadata": {}
            },
            {
                "title": "Unsafe eval() Usage",
                "description": "Use of eval() can lead to code injection",
                "category": FindingCategory.SECURITY,
                "risk_level": RiskLevel.MEDIUM,
                "file_path": "utils.py",
                "line_number": 42,
                "rule_id": "unsafe_eval",
                "metadata": {}
            }
        ]
    
    return {
        "project_id": request.project_id,
        "findings": findings,
        "findings_count": len(findings)
    }


@app.get("/rules")
async def list_rules():
    """List available analysis rules"""
    return {
        "rules": [
            {
                "id": rule_id,
                "category": config["category"],
                "default_risk": config["risk"]
            }
            for rule_id, config in SECURITY_PATTERNS.items()
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8005)

