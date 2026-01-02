#!/bin/bash

# Start all AutoGuard AI services
# This script starts all services in development mode

echo "Starting AutoGuard AI services..."

# Start database and Redis
docker-compose up -d postgres redis

# Wait for services to be ready
echo "Waiting for database..."
sleep 5

# Initialize database
python scripts/init_db.py

# Start services in background
echo "Starting microservices..."

# API Gateway
uvicorn api_gateway.main:app --host 0.0.0.0 --port 8000 &
echo "API Gateway started on port 8000"

# Core services
uvicorn services.auth.main:app --host 0.0.0.0 --port 8001 &
uvicorn services.org.main:app --host 0.0.0.0 --port 8002 &
uvicorn services.project.main:app --host 0.0.0.0 --port 8003 &
uvicorn services.orchestrator.main:app --host 0.0.0.0 --port 8004 &

# Analysis services
uvicorn services.code_analysis.main:app --host 0.0.0.0 --port 8005 &
uvicorn services.dependency.main:app --host 0.0.0.0 --port 8006 &
uvicorn services.infrastructure.main:app --host 0.0.0.0 --port 8007 &

# AI services
uvicorn services.risk_engine.main:app --host 0.0.0.0 --port 8008 &
uvicorn services.recommendation.main:app --host 0.0.0.0 --port 8009 &
uvicorn services.report.main:app --host 0.0.0.0 --port 8010 &

echo "All services started!"
echo "API Gateway: http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"

# Wait for user interrupt
wait

