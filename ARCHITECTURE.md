# AutoGuard AI Architecture

## System Overview

AutoGuard AI is built as a microservices architecture with autonomous scanning capabilities. The system is designed to be scalable, maintainable, and extensible.

## Architecture Diagram

```
                        ┌──────────────┐
                        │   Web UI     │ (optional)
                        └──────┬───────┘
                               │
                        ┌──────▼───────┐
                        │ API Gateway  │
                        └──────┬───────┘
        ┌──────────────────────┼──────────────────────┐
        │                      │                      │
┌───────▼────────┐   ┌─────────▼────────┐   ┌─────────▼────────┐
│ Auth Service   │   │ Org / Tenant Svc │   │ Project Registry │
└────────────────┘   └──────────────────┘   └──────────────────┘
        │
┌───────▼───────────────┐
│ Scan Orchestrator Svc │
│ (Autonomous Engine)   │
└───────┬───────────────┘
        │
┌───────▼────────┐  ┌─────────▼─────────┐  ┌─────────▼─────────┐
│ Code Analysis  │  │ Dependency Scanner│  │ Infra Analysis    │
│ Service        │  │ (CVE, versions)   │  │ (IaC & Containers)│
└───────┬────────┘  └─────────┬─────────┘  └─────────┬─────────┘
        │                     │                      │
        └──────────────┬──────┴──────────────┬───────┘
                       ▼                     ▼
              ┌────────────────┐   ┌──────────────────┐
              │ AI Risk Engine │   │ Recommendation AI │
              └────────────────┘   └──────────────────┘
                       │
              ┌────────▼────────┐
              │ Report & Audit  │
              │ Service         │
              └─────────────────┘
```

## Core Services

### 1. API Gateway
- **Port**: 8000
- **Purpose**: Single entry point for all client requests
- **Responsibilities**:
  - Request routing
  - Service discovery
  - Health checks
  - Authentication middleware

### 2. Auth Service
- **Port**: 8001
- **Purpose**: Authentication and authorization
- **Features**:
  - User registration
  - JWT token generation
  - Password hashing
  - User management

### 3. Organization Service
- **Port**: 8002
- **Purpose**: Multi-tenant organization management
- **Features**:
  - Organization CRUD
  - Tenant isolation
  - Organization settings

### 4. Project Registry Service
- **Port**: 8003
- **Purpose**: Manages registered projects
- **Features**:
  - Project registration
  - Repository configuration
  - Scan scheduling configuration

### 5. Scan Orchestrator Service
- **Port**: 8004
- **Purpose**: Autonomous scanning engine
- **Features**:
  - Scheduled scans (cron-based)
  - On-demand scan triggers
  - Scan coordination
  - Background job processing

### 6. Code Analysis Service
- **Port**: 8005
- **Purpose**: Static code analysis
- **Features**:
  - Pattern-based detection
  - Security vulnerability detection
  - Code quality checks
  - Deprecated API detection

### 7. Dependency Scanner Service
- **Port**: 8006
- **Purpose**: Dependency and CVE scanning
- **Features**:
  - Package version checking
  - CVE database lookup
  - Outdated dependency detection
  - End-of-life detection

### 8. Infrastructure Analysis Service
- **Port**: 8007
- **Purpose**: IaC and container analysis
- **Features**:
  - Dockerfile analysis
  - Kubernetes YAML analysis
  - Terraform analysis
  - Security misconfiguration detection

### 9. AI Risk Engine Service
- **Port**: 8008
- **Purpose**: Risk scoring and classification
- **Features**:
  - Multi-factor risk scoring
  - Risk level classification
  - Finding prioritization
  - Pattern-based scoring

### 10. Recommendation AI Service
- **Port**: 8009
- **Purpose**: Automated fix suggestions
- **Features**:
  - Template-based recommendations
  - Context-aware suggestions
  - Effort estimation
  - Actionable guidance

### 11. Report & Audit Service
- **Port**: 8010
- **Purpose**: Report generation and audit trails
- **Features**:
  - Scan report generation
  - Historical trend analysis
  - Compliance reporting
  - Audit logging

## Data Flow

### Scan Execution Flow

1. **Trigger**: Scan triggered by scheduler or user
2. **Orchestration**: Orchestrator creates scan record
3. **Parallel Scanning**: 
   - Code Analysis Service scans source code
   - Dependency Scanner analyzes dependencies
   - Infrastructure Service analyzes IaC
4. **Risk Scoring**: Risk Engine scores all findings
5. **Recommendations**: Recommendation AI generates fixes
6. **Reporting**: Report Service generates final report

### Authentication Flow

1. User registers/logs in via Auth Service
2. Auth Service generates JWT token
3. Token included in subsequent requests
4. API Gateway validates token
5. Request forwarded to appropriate service

## Database Schema

### Core Tables

- `users`: User accounts
- `organizations`: Multi-tenant organizations
- `projects`: Registered projects
- `scans`: Scan execution records
- `findings`: Detected issues
- `recommendations`: Generated recommendations
- `reports`: Generated reports

## Technology Stack

- **Framework**: FastAPI (Python)
- **Database**: PostgreSQL
- **Cache**: Redis (optional)
- **Task Queue**: APScheduler (for orchestrator)
- **Authentication**: JWT (python-jose)
- **Containerization**: Docker & Docker Compose

## Scalability Considerations

- **Horizontal Scaling**: Each service can be scaled independently
- **Database**: Connection pooling, read replicas
- **Caching**: Redis for frequently accessed data
- **Async Processing**: Background tasks for long-running scans
- **Load Balancing**: API Gateway can be load-balanced

## Security Considerations

- **Authentication**: JWT-based authentication
- **Authorization**: Role-based access control (can be extended)
- **Data Isolation**: Multi-tenant data separation
- **Secrets Management**: Environment variables (use secret management in production)
- **Input Validation**: Pydantic models for validation

## Deployment

### Development
```bash
docker-compose up
```

### Production
- Use Kubernetes or similar orchestration
- Separate databases per environment
- Use managed services (RDS, ElastiCache)
- Implement proper secret management
- Set up monitoring and logging

## Future Enhancements

- Real-time notifications
- Webhook integrations
- Advanced ML models for risk prediction
- Integration with CI/CD pipelines
- Custom rule definitions
- Team collaboration features

