"""
API Gateway - Entry point for all client requests
"""
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx
import os
from dotenv import load_dotenv
from loguru import logger

load_dotenv()

app = FastAPI(
    title="AutoGuard AI API Gateway",
    description="Autonomous Code & Infrastructure Maintenance Assistant",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service URLs
SERVICE_URLS = {
    "auth": os.getenv("AUTH_SERVICE_URL", "http://localhost:8001"),
    "org": os.getenv("ORG_SERVICE_URL", "http://localhost:8002"),
    "project": os.getenv("PROJECT_SERVICE_URL", "http://localhost:8003"),
    "orchestrator": os.getenv("ORCHESTRATOR_SERVICE_URL", "http://localhost:8004"),
    "code_analysis": os.getenv("CODE_ANALYSIS_SERVICE_URL", "http://localhost:8005"),
    "dependency": os.getenv("DEPENDENCY_SERVICE_URL", "http://localhost:8006"),
    "infrastructure": os.getenv("INFRASTRUCTURE_SERVICE_URL", "http://localhost:8007"),
    "risk": os.getenv("RISK_ENGINE_SERVICE_URL", "http://localhost:8008"),
    "recommendation": os.getenv("RECOMMENDATION_SERVICE_URL", "http://localhost:8009"),
    "report": os.getenv("REPORT_SERVICE_URL", "http://localhost:8010"),
}


async def proxy_request(service: str, path: str, method: str = "GET", **kwargs):
    """Proxy request to microservice"""
    if service not in SERVICE_URLS:
        raise HTTPException(status_code=404, detail=f"Service {service} not found")
    
    url = f"{SERVICE_URLS[service]}{path}"
    
    try:
        async with httpx.AsyncClient() as client:
            if method.upper() == "GET":
                response = await client.get(url, **kwargs)
            elif method.upper() == "POST":
                response = await client.post(url, **kwargs)
            elif method.upper() == "PUT":
                response = await client.put(url, **kwargs)
            elif method.upper() == "DELETE":
                response = await client.delete(url, **kwargs)
            else:
                raise HTTPException(status_code=405, detail="Method not allowed")
            
            return JSONResponse(
                content=response.json() if response.content else {},
                status_code=response.status_code
            )
    except httpx.RequestError as e:
        logger.error(f"Service {service} error: {e}")
        raise HTTPException(status_code=503, detail=f"Service {service} unavailable")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "AutoGuard AI API Gateway",
        "status": "healthy",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Health check with service status"""
    services_status = {}
    for service_name, service_url in SERVICE_URLS.items():
        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                response = await client.get(f"{service_url}/health")
                services_status[service_name] = "healthy" if response.status_code == 200 else "unhealthy"
        except:
            services_status[service_name] = "unavailable"
    
    return {
        "gateway": "healthy",
        "services": services_status
    }


# Auth routes
@app.post("/api/v1/auth/register")
async def register(request: Request):
    """Register new user"""
    body = await request.json()
    return await proxy_request("auth", "/register", "POST", json=body)


@app.post("/api/v1/auth/login")
async def login(request: Request):
    """User login"""
    body = await request.json()
    return await proxy_request("auth", "/login", "POST", json=body)


# Organization routes
@app.get("/api/v1/organizations")
async def list_organizations(request: Request):
    """List organizations"""
    headers = dict(request.headers)
    return await proxy_request("org", "/organizations", "GET", headers=headers)


@app.post("/api/v1/organizations")
async def create_organization(request: Request):
    """Create organization"""
    body = await request.json()
    headers = dict(request.headers)
    return await proxy_request("org", "/organizations", "POST", json=body, headers=headers)


# Project routes
@app.get("/api/v1/projects")
async def list_projects(request: Request):
    """List projects"""
    headers = dict(request.headers)
    params = dict(request.query_params)
    return await proxy_request("project", "/projects", "GET", headers=headers, params=params)


@app.post("/api/v1/projects")
async def create_project(request: Request):
    """Create project"""
    body = await request.json()
    headers = dict(request.headers)
    return await proxy_request("project", "/projects", "POST", json=body, headers=headers)


@app.get("/api/v1/projects/{project_id}")
async def get_project(project_id: int, request: Request):
    """Get project details"""
    headers = dict(request.headers)
    return await proxy_request("project", f"/projects/{project_id}", "GET", headers=headers)


# Scan routes
@app.post("/api/v1/projects/{project_id}/scans")
async def trigger_scan(project_id: int, request: Request):
    """Trigger scan for project"""
    body = await request.json()
    headers = dict(request.headers)
    return await proxy_request("orchestrator", f"/projects/{project_id}/scans", "POST", json=body, headers=headers)


@app.get("/api/v1/projects/{project_id}/scans")
async def list_scans(project_id: int, request: Request):
    """List scans for project"""
    headers = dict(request.headers)
    return await proxy_request("orchestrator", f"/projects/{project_id}/scans", "GET", headers=headers)


# Report routes
@app.get("/api/v1/projects/{project_id}/reports")
async def get_reports(project_id: int, request: Request):
    """Get reports for project"""
    headers = dict(request.headers)
    return await proxy_request("report", f"/projects/{project_id}/reports", "GET", headers=headers)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

