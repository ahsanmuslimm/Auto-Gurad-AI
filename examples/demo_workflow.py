"""
Demo workflow script - Demonstrates AutoGuard AI capabilities
"""
import asyncio
import httpx
import json
from typing import Dict, Any


BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"


async def register_user(email: str, password: str, full_name: str) -> Dict[str, Any]:
    """Register a new user"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_BASE}/auth/register",
            json={
                "email": email,
                "password": password,
                "full_name": full_name
            }
        )
        return response.json()


async def login(email: str, password: str) -> str:
    """Login and get access token"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_BASE}/auth/login",
            data={
                "username": email,
                "password": password
            }
        )
        data = response.json()
        return data.get("access_token")


async def create_organization(token: str, name: str, slug: str) -> Dict[str, Any]:
    """Create an organization"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_BASE}/organizations",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "name": name,
                "slug": slug,
                "description": "Demo organization"
            }
        )
        return response.json()


async def create_project(token: str, org_id: int, name: str, repo_url: str) -> Dict[str, Any]:
    """Create a project"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_BASE}/projects",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "name": name,
                "organization_id": org_id,
                "project_type": "code_repository",
                "repository_url": repo_url,
                "scan_enabled": True,
                "scan_schedule": "0 0 * * *"  # Daily at midnight
            }
        )
        return response.json()


async def trigger_scan(token: str, project_id: int) -> Dict[str, Any]:
    """Trigger a scan for a project"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_BASE}/projects/{project_id}/scans",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "scan_type": "full"
            }
        )
        return response.json()


async def get_reports(token: str, project_id: int) -> Dict[str, Any]:
    """Get reports for a project"""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{API_BASE}/projects/{project_id}/reports",
            headers={"Authorization": f"Bearer {token}"}
        )
        return response.json()


async def main():
    """Main demo workflow"""
    print("=" * 60)
    print("AutoGuard AI - Demo Workflow")
    print("=" * 60)
    print()
    
    # Step 1: Register user
    print("1. Registering user...")
    try:
        user = await register_user(
            email="demo@example.com",
            password="demopassword123",
            full_name="Demo User"
        )
        print(f"   ✓ User registered: {user.get('email')}")
    except Exception as e:
        print(f"   ⚠ User may already exist: {e}")
    
    # Step 2: Login
    print("\n2. Logging in...")
    token = await login("demo@example.com", "demopassword123")
    print(f"   ✓ Login successful")
    
    # Step 3: Create organization
    print("\n3. Creating organization...")
    org = await create_organization(token, "Demo Org", "demo-org")
    org_id = org.get("id")
    print(f"   ✓ Organization created: {org.get('name')} (ID: {org_id})")
    
    # Step 4: Create project
    print("\n4. Creating project...")
    project = await create_project(
        token,
        org_id,
        "Demo Project",
        "https://github.com/example/demo-repo"
    )
    project_id = project.get("id")
    print(f"   ✓ Project created: {project.get('name')} (ID: {project_id})")
    
    # Step 5: Trigger scan
    print("\n5. Triggering scan...")
    scan = await trigger_scan(token, project_id)
    scan_id = scan.get("scan_id")
    print(f"   ✓ Scan triggered (ID: {scan_id})")
    print(f"   ⏳ Scan is running in background...")
    
    # Step 6: Wait and get reports
    print("\n6. Waiting for scan to complete...")
    await asyncio.sleep(5)  # Wait a bit for scan to process
    
    print("\n7. Fetching reports...")
    reports = await get_reports(token, project_id)
    if reports:
        latest_report = reports[0]
        print(f"   ✓ Found {len(reports)} report(s)")
        if latest_report.get("risk_score"):
            print(f"   📊 Risk Score: {latest_report['risk_score']:.2f}")
        if latest_report.get("findings_summary"):
            summary = latest_report["findings_summary"]
            print(f"   📋 Total Findings: {summary.get('total', 0)}")
    else:
        print("   ⚠ No reports yet (scan may still be processing)")
    
    print("\n" + "=" * 60)
    print("Demo workflow completed!")
    print("=" * 60)
    print("\nNext steps:")
    print("- View API documentation: http://localhost:8000/docs")
    print("- Check scan status via API")
    print("- Review findings and recommendations")


if __name__ == "__main__":
    print("\n⚠ Make sure all services are running before executing this demo!")
    print("   Start services with: docker-compose up\n")
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user")
    except Exception as e:
        print(f"\n\nError: {e}")
        print("Make sure all services are running and accessible")

