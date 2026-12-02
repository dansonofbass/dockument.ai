FROM python:3.12-slim
WORKDIR /app
COPY apps/api/requirements.lock /tmp/requirements.lock
RUN pip install --no-cache-dir -r /tmp/requirements.lock
COPY apps/api apps/api
COPY packages packages
COPY reports/evaluations/latest.json reports/evaluations/latest.json
RUN pip install --no-deps -e apps/api && mkdir -p runtime/files && useradd --uid 10001 --create-home dockument && chown -R dockument:dockument /app
USER dockument
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0"]
