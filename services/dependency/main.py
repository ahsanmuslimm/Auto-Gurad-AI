"""
Dependency Scanner - CVE detection and version checking
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import json
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from shared.models.finding import FindingCategory, RiskLevel

app = FastAPI(title="Dependency Scanner Service", version="1.0.0")


class ScanRequest(BaseModel):
    project_id: int
    repository_url: Optional[str] = None
    manifest_path: Optional[str] = None


# Mock CVE database (in production, use real CVE feeds)
CVE_DATABASE = {
    "flask": {
        "1.0.0": {
            "cves": ["CVE-2023-12345"],
            "severity": "high",
            "description": "SQL injection vulnerability"
        },
        "2.0.0": {
            "cves": [],
            "severity": None
        }
    },
    "requests": {
        "2.25.0": {
            "cves": ["CVE-2023-12346"],
            "severity": "medium",
            "description": "SSRF vulnerability"
        },
        "2.28.0": {
            "cves": [],
            "severity": None
        }
    }
}

# Latest versions (in production, fetch from package registries)
LATEST_VERSIONS = {
    "flask": "3.0.0",
    "requests": "2.31.0",
    "django": "4.2.0",
    "numpy": "1.26.0",
    "pandas": "2.1.0"
}


def parse_requirements_txt(content: str) -> Dict[str, str]:
    """Parse requirements.txt"""
    dependencies = {}
    for line in content.split('\n'):
        line = line.strip()
        if line and not line.startswith('#'):
            # Handle formats like: package==1.0.0, package>=1.0.0, package~=1.0.0
            if '==' in line:
                parts = line.split('==')
                if len(parts) == 2:
                    dependencies[parts[0].strip()] = parts[1].strip()
            elif '>=' in line:
                parts = line.split('>=')
                if len(parts) == 2:
                    dependencies[parts[0].strip()] = parts[1].strip()
    return dependencies


def parse_package_json(content: str) -> Dict[str, str]:
    """Parse package.json"""
    try:
        data = json.loads(content)
        deps = {}
        all_deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
        for pkg, version in all_deps.items():
            # Remove ^, ~, etc.
            version = version.replace('^', '').replace('~', '').replace('>=', '')
            deps[pkg] = version
        return deps
    except:
        return {}


def check_dependency(package: str, version: str) -> List[Dict[str, Any]]:
    """Check a single dependency for issues"""
    findings = []
    
    # Check for CVEs
    if package.lower() in CVE_DATABASE:
        package_data = CVE_DATABASE[package.lower()]
        if version in package_data:
            cve_info = package_data[version]
            if cve_info["cves"]:
                for cve_id in cve_info["cves"]:
                    findings.append({
                        "title": f"Vulnerability in {package} {version}",
                        "description": f"{cve_id}: {cve_info.get('description', 'Security vulnerability detected')}",
                        "category": FindingCategory.DEPENDENCY,
                        "risk_level": RiskLevel.HIGH if cve_info["severity"] == "high" else RiskLevel.MEDIUM,
                        "file_path": "requirements.txt",
                        "rule_id": "cve_detection",
                        "metadata": {
                            "package": package,
                            "version": version,
                            "cve_id": cve_id,
                            "cve_score": 0.8 if cve_info["severity"] == "high" else 0.5
                        }
                    })
    
    # Check if outdated
    if package.lower() in LATEST_VERSIONS:
        latest = LATEST_VERSIONS[package.lower()]
        if version != latest:
            findings.append({
                "title": f"Outdated package: {package}",
                "description": f"{package} {version} is outdated. Latest version is {latest}",
                "category": FindingCategory.DEPENDENCY,
                "risk_level": RiskLevel.LOW,
                "file_path": "requirements.txt",
                "rule_id": "outdated_package",
                "metadata": {
                    "package": package,
                    "current_version": version,
                    "recommended_version": latest
                }
            })
    
    return findings


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "dependency"}


@app.post("/scan")
async def scan_dependencies(request: ScanRequest):
    """Scan dependencies for vulnerabilities"""
    findings = []
    
    # If manifest_path provided, scan it
    if request.manifest_path and os.path.exists(request.manifest_path):
        with open(request.manifest_path, 'r') as f:
            content = f.read()
            if request.manifest_path.endswith('requirements.txt'):
                dependencies = parse_requirements_txt(content)
            elif request.manifest_path.endswith('package.json'):
                dependencies = parse_package_json(content)
            else:
                dependencies = {}
            
            for package, version in dependencies.items():
                package_findings = check_dependency(package, version)
                findings.extend(package_findings)
    
    # If repository_url provided, simulate scanning
    elif request.repository_url:
        # Simulate findings for demo
        findings = [
            {
                "title": "Vulnerability in flask 1.0.0",
                "description": "CVE-2023-12345: SQL injection vulnerability",
                "category": FindingCategory.DEPENDENCY,
                "risk_level": RiskLevel.HIGH,
                "file_path": "requirements.txt",
                "rule_id": "cve_detection",
                "metadata": {
                    "package": "flask",
                    "version": "1.0.0",
                    "cve_id": "CVE-2023-12345",
                    "cve_score": 0.8,
                    "recommended_version": "3.0.0"
                }
            },
            {
                "title": "Outdated package: requests",
                "description": "requests 2.25.0 is outdated. Latest version is 2.31.0",
                "category": FindingCategory.DEPENDENCY,
                "risk_level": RiskLevel.LOW,
                "file_path": "requirements.txt",
                "rule_id": "outdated_package",
                "metadata": {
                    "package": "requests",
                    "current_version": "2.25.0",
                    "recommended_version": "2.31.0"
                }
            }
        ]
    
    return {
        "project_id": request.project_id,
        "findings": findings,
        "findings_count": len(findings)
    }


@app.get("/cves/{package}/{version}")
async def get_cves(package: str, version: str):
    """Get CVEs for a specific package version"""
    if package.lower() in CVE_DATABASE:
        package_data = CVE_DATABASE[package.lower()]
        if version in package_data:
            return {
                "package": package,
                "version": version,
                "cves": package_data[version].get("cves", [])
            }
    return {"package": package, "version": version, "cves": []}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8006)

