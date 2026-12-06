# Fuel Import Risk Monitor: API and dashboard share one image.
# Model outputs are not baked in: Datasets/ and Results/ are mounted read-only (see docker-compose.yml).
# Prerequisite on the host: python run.py verify_data passes (restore the frozen data bundle, docs/reproducibility.md).
FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1
COPY requirements-monitor.lock .
RUN pip install --no-cache-dir --require-hashes -r requirements-monitor.lock
COPY config/ config/
COPY Utils/ Utils/
COPY ETL/ ETL/
COPY Models/ Models/
COPY Monitor/ Monitor/
RUN useradd --create-home monitor
USER monitor
EXPOSE 8000 8501
# docker compose up --build   ->  API on http://localhost:8000/docs, dashboard on http://localhost:8501
