FROM python:3.11-slim
WORKDIR /app
# COPY services/users-svc/requirements.txt ./requirements.txt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# COPY services/users-svc/ /app/
COPY . .
COPY --from=shared utils/ utils/
# COPY shared/utils /app/utils
ENV PYTHONPATH=/app
EXPOSE 8080
CMD ["uvicorn","app:app","--host","0.0.0.0","--port","8080"]
