
# Builder stage
FROM python:3.11-slim AS builder
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends build-essential gcc libpq-dev && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --upgrade pip setuptools wheel && pip install --prefix=/install --no-cache-dir -r requirements.txt

# Final stage
FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH="/opt/venv/bin:$PATH" FLASK_ENV=production
RUN addgroup --system app && adduser --system --ingroup app app
COPY --from=builder /install /opt/venv
WORKDIR /app
COPY . /app
RUN chown -R app:app /app
USER app
EXPOSE 10000
RUN ["chmod", "+x", "/app/start.sh"]
CMD ["/app/start.sh"]
