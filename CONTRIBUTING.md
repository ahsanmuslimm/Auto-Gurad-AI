# Contributing to AutoGuard AI

Thank you for your interest in contributing to AutoGuard AI!

## Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd autoguard-ai
   ```

2. **Set up virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Start services with Docker**
   ```bash
   docker-compose up -d postgres redis
   ```

6. **Initialize database**
   ```bash
   python scripts/init_db.py
   ```

7. **Run services**
   ```bash
   # API Gateway
   uvicorn api_gateway.main:app --reload --port 8000
   
   # Individual services (in separate terminals)
   uvicorn services.auth.main:app --reload --port 8001
   uvicorn services.org.main:app --reload --port 8002
   # ... etc
   ```

## Project Structure

- `api_gateway/`: API Gateway service
- `services/`: Individual microservices
- `shared/`: Shared libraries and models
- `scripts/`: Utility scripts
- `tests/`: Test suite
- `config/`: Configuration files

## Code Style

- Follow PEP 8 for Python code
- Use type hints where possible
- Document functions and classes
- Write descriptive commit messages

## Testing

```bash
pytest tests/
```

## Submitting Changes

1. Create a feature branch
2. Make your changes
3. Write/update tests
4. Ensure all tests pass
5. Submit a pull request

## Questions?

Open an issue for questions or discussions.

