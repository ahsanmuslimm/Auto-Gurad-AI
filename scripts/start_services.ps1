# PowerShell script to start all AutoGuard AI services

Write-Host "Starting AutoGuard AI services..." -ForegroundColor Green

# Start database and Redis
docker-compose up -d postgres redis

# Wait for services to be ready
Write-Host "Waiting for database..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Initialize database
python scripts/init_db.py

Write-Host "Starting microservices..." -ForegroundColor Green

# Start services in background jobs
Start-Job -ScriptBlock { uvicorn api_gateway.main:app --host 0.0.0.0 --port 8000 }
Start-Job -ScriptBlock { uvicorn services.auth.main:app --host 0.0.0.0 --port 8001 }
Start-Job -ScriptBlock { uvicorn services.org.main:app --host 0.0.0.0 --port 8002 }
Start-Job -ScriptBlock { uvicorn services.project.main:app --host 0.0.0.0 --port 8003 }
Start-Job -ScriptBlock { uvicorn services.orchestrator.main:app --host 0.0.0.0 --port 8004 }
Start-Job -ScriptBlock { uvicorn services.code_analysis.main:app --host 0.0.0.0 --port 8005 }
Start-Job -ScriptBlock { uvicorn services.dependency.main:app --host 0.0.0.0 --port 8006 }
Start-Job -ScriptBlock { uvicorn services.infrastructure.main:app --host 0.0.0.0 --port 8007 }
Start-Job -ScriptBlock { uvicorn services.risk_engine.main:app --host 0.0.0.0 --port 8008 }
Start-Job -ScriptBlock { uvicorn services.recommendation.main:app --host 0.0.0.0 --port 8009 }
Start-Job -ScriptBlock { uvicorn services.report.main:app --host 0.0.0.0 --port 8010 }

Write-Host "All services started!" -ForegroundColor Green
Write-Host "API Gateway: http://localhost:8000" -ForegroundColor Cyan
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Cyan

Write-Host "`nPress Ctrl+C to stop all services" -ForegroundColor Yellow

# Keep script running
try {
    while ($true) {
        Start-Sleep -Seconds 1
    }
} finally {
    Write-Host "Stopping services..." -ForegroundColor Yellow
    Get-Job | Stop-Job
    Get-Job | Remove-Job
}

