# AutoGuard AI - Quick Start Guide

## Prerequisites

- Python 3.10 or higher
- Docker and Docker Compose
- PostgreSQL 14+ (or use Docker)
- Redis (optional, for caching)

## Installation Steps

### 1. Clone and Setup

```bash
# Navigate to project directory
cd autoguard-ai

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
# At minimum, update:
# - DATABASE_URL
# - JWT_SECRET_KEY (use a strong secret in production)
```

### 3. Start Infrastructure

```bash
# Start PostgreSQL and Redis
docker-compose up -d postgres redis

# Wait a few seconds for services to start
```

### 4. Initialize Database

```bash
# Create database tables
python scripts/init_db.py

# (Optional) Create admin user
python scripts/create_admin.py --email admin@example.com --password yourpassword
```

### 5. Start Services

#### Option A: Using Docker Compose (Recommended for Development)

```bash
docker-compose up
```

#### Option B: Manual Start (For Development)

**Windows (PowerShell):**
```powershell
.\scripts\start_services.ps1
```

**Linux/Mac:**
```bash
chmod +x scripts/start_services.sh
./scripts/start_services.sh
```

#### Option C: Start Individual Services

```bash
# Terminal 1 - API Gateway
uvicorn api_gateway.main:app --reload --port 8000

# Terminal 2 - Auth Service
uvicorn services.auth.main:app --reload --port 8001

# Terminal 3 - Organization Service
uvicorn services.org.main:app --reload --port 8002

# Terminal 4 - Project Service
uvicorn services.project.main:app --reload --port 8003

# Terminal 5 - Orchestrator
uvicorn services.orchestrator.main:app --reload --port 8004

# Continue for other services...
```

### 6. Verify Installation

```bash
# Check API Gateway health
curl http://localhost:8000/health

# Check service health
curl http://localhost:8000/health

# View API documentation
# Open browser: http://localhost:8000/docs
```

## First Steps

### 1. Register a User

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword",
    "full_name": "Test User"
  }'
```

### 2. Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=securepassword"
```

Save the `access_token` from the response.

### 3. Create Organization

```bash
curl -X POST http://localhost:8000/api/v1/organizations \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "My Organization",
    "slug": "my-org",
    "description": "Test organization"
  }'
```

### 4. Create Project

```bash
curl -X POST http://localhost:8000/api/v1/projects \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "My Project",
    "organization_id": 1,
    "project_type": "code_repository",
    "repository_url": "https://github.com/example/repo",
    "scan_enabled": true,
    "scan_schedule": "0 0 * * *"
  }'
```

### 5. Trigger Scan

```bash
curl -X POST http://localhost:8000/api/v1/projects/1/scans \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "scan_type": "full"
  }'
```

### 6. View Reports

```bash
curl http://localhost:8000/api/v1/projects/1/reports \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## API Documentation

Once services are running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Troubleshooting

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker ps

# Check database logs
docker-compose logs postgres

# Test connection
psql -h localhost -U autoguard -d autoguard_db
```

### Service Not Starting

1. Check if port is already in use:
   ```bash
   # Windows
   netstat -ano | findstr :8000
   
   # Linux/Mac
   lsof -i :8000
   ```

2. Check service logs:
   ```bash
   docker-compose logs <service-name>
   ```

### Import Errors

Make sure you're in the project root directory and virtual environment is activated:
```bash
# Verify Python path
python -c "import sys; print(sys.path)"

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## Next Steps

- Read [ARCHITECTURE.md](ARCHITECTURE.md) for system design
- Read [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines
- Explore the API documentation at http://localhost:8000/docs
- Customize scan rules and patterns
- Integrate with your CI/CD pipeline

## Production Deployment

For production deployment:

1. Use environment-specific `.env` files
2. Set strong `JWT_SECRET_KEY`
3. Use managed database (RDS, Cloud SQL, etc.)
4. Set up proper secret management
5. Configure HTTPS/TLS
6. Set up monitoring and logging
7. Use container orchestration (Kubernetes, ECS, etc.)
8. Implement proper backup strategies

## Support

For issues and questions:
- Check existing issues
- Review documentation
- Open a new issue with details

