# One image that serves both screens and API. See docs/engineering/deployment.md.
ARG IMAGE_REGISTRY=docker.io/library

FROM ${IMAGE_REGISTRY}/node:24-slim AS screens
ARG NPM_REGISTRY=https://registry.npmjs.org
WORKDIR /build/app/web
COPY app/web/package.json app/web/package-lock.json ./
RUN npm ci --no-audit --no-fund --registry="$NPM_REGISTRY" --replace-registry-host=always
COPY specs/api.yaml specs/copy.fa.yaml /build/specs/
COPY docs/design /build/docs/design
COPY app/web ./
RUN npm run build

FROM ${IMAGE_REGISTRY}/python:3.14-slim
ARG PIP_INDEX=https://pypi.org/simple
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 UV_COMPILE_BYTECODE=1 \
    PYTHONPATH=/srv/app/server SPECS_DIR=/srv/specs WEB_DIR=/srv/app/web/dist PATH=/srv/app/.venv/bin:$PATH
WORKDIR /srv/app
COPY app/pyproject.toml app/uv.lock ./
RUN pip install --no-cache-dir --index-url "$PIP_INDEX" uv \
 && uv sync --frozen --no-dev --no-cache --default-index "$PIP_INDEX" \
 && pip uninstall -y uv
COPY specs/api.yaml specs/copy.fa.yaml /srv/specs/
COPY app/server ./server
COPY --from=screens /build/app/web/dist ./web/dist
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --start-interval=1s \
  CMD ["python", "-c", "import urllib.request as r; r.urlopen('http://127.0.0.1:8000/api/health', timeout=4)"]
CMD ["uvicorn", "nobati.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--no-server-header", "--timeout-graceful-shutdown", "10"]
