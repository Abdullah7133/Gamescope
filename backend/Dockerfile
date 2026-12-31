FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
# Defaults match the project's existing pinned ML requirements. Set build args
# to the versions used to generate your trusted joblib file if they differ.
ARG SKLEARN_VERSION=1.10.0
ARG NUMPY_VERSION=2.5.5
ARG PANDAS_VERSION=3.1.2
ARG SCIPY_VERSION=1.18.1
ARG JOBLIB_VERSION=1.6.0
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY backend/requirements-api.txt /tmp/requirements-api.txt
RUN pip install --no-cache-dir -r /tmp/requirements-api.txt \
    "scikit-learn==${SKLEARN_VERSION}" "numpy==${NUMPY_VERSION}" \
    "pandas==${PANDAS_VERSION}" "scipy==${SCIPY_VERSION}" "joblib==${JOBLIB_VERSION}"
COPY backend/__init__.py backend/__init__.py
COPY backend/app backend/app
COPY backend/rag backend/rag
COPY knowledge_base knowledge_base
COPY docs/data_dictionary.md docs/data_dictionary.md
COPY docs/data_cleaning.md docs/data_cleaning.md
RUN mkdir -p data/processed backend/ml && useradd --create-home --uid 10001 gamescope && chown gamescope data/processed backend/ml
USER gamescope
EXPOSE 8000
CMD ["sh", "-c", "exec python -m uvicorn backend.app.main:app --host 0.0.0.0 --port \"${PORT:-8000}\""]
