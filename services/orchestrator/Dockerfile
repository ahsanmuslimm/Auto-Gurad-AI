FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY services/orchestrator/ ./services/orchestrator/
COPY shared/ ./shared/

CMD ["python", "-m", "services.orchestrator.main"]

