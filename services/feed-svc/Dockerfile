FROM python:3.11-slim

WORKDIR /app

COPY services/feed-svc/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Service code
COPY services/feed-svc/ /app/
# Shared utils package
COPY shared/utils /app/utils

# Make /app the import root so "from utils..." works
ENV PYTHONPATH=/app

EXPOSE 8080
CMD ["uvicorn","app:app","--host","0.0.0.0","--port","8080"]
