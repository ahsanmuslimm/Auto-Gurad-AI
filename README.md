# AutoGuard AI – Autonomous Code & Infrastructure Maintenance Assistant

AutoGuard AI is an AI-powered SaaS platform that continuously monitors application source code, dependency manifests, Infrastructure-as-Code (IaC) configurations, and container artifacts. The system autonomously detects outdated libraries, security vulnerabilities (CVEs), configuration misalignments, and infrastructure drift.

## 🏗️ Architecture

AutoGuard AI follows a microservices architecture with the following core components:

- **API Gateway**: Entry point for all client requests
- **Auth Service**: Authentication and authorization
- **Org/Tenant Service**: Multi-tenant organization management
- **Project Registry**: Manages registered projects and repositories
- **Scan Orchestrator**: Autonomous engine that schedules and coordinates scans
- **Code Analysis Service**: Static code analysis
- **Dependency Scanner**: CVE detection and version checking
- **Infrastructure Analysis Service**: IaC and container analysis
- **AI Risk Engine**: Risk classification and scoring
- **Recommendation AI**: Automated fix suggestions
- **Report & Audit Service**: Report generation and audit trails

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- PostgreSQL 14+
- Redis (optional, for caching)
- Docker & Docker Compose (for containerized deployment)

### Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up environment variables (see `.env.example`)
4. Initialize the database:
   ```bash
   python scripts/init_db.py
   ```
5. Start the services:
   ```bash
   docker-compose up
   ```

## 📁 Project Structure

```
autoguard-ai/
├── api_gateway/          # API Gateway service
├── services/
│   ├── auth/             # Authentication service
│   ├── org/              # Organization/Tenant service
│   ├── project/          # Project Registry service
│   ├── orchestrator/     # Scan Orchestrator
│   ├── code_analysis/    # Static code analysis
│   ├── dependency/       # Dependency scanner
│   ├── infrastructure/   # Infrastructure analysis
│   ├── risk_engine/      # AI Risk Engine
│   ├── recommendation/   # Recommendation AI
│   └── report/           # Report & Audit service
├── shared/               # Shared libraries
│   ├── models/           # Data models
│   ├── database/         # Database utilities
│   └── ai/               # AI utilities
├── config/               # Configuration files
├── scripts/              # Utility scripts
└── tests/                # Test suite
```

## 🔧 Configuration

Copy `.env.example` to `.env` and configure:

- Database connection strings
- Redis connection (optional)
- API keys for external services
- JWT secrets
- Service ports

## 📊 Features

- **Autonomous Scanning**: Continuous, scheduled monitoring
- **Multi-Tenant**: Isolated organizations and projects
- **Security Detection**: CVE mapping and vulnerability scanning
- **Infrastructure Analysis**: IaC and container security
- **AI-Powered Risk Scoring**: Intelligent prioritization
- **Automated Recommendations**: Actionable fix suggestions
- **Audit-Ready Reports**: Compliance and historical analysis

## 🧪 Testing

```bash
pytest tests/
```

## 📝 License

MIT License

