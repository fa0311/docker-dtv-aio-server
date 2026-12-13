FROM python:3.13 AS build
COPY --from=ghcr.io/astral-sh/uv:0.13.15 /uv /bin/uv

WORKDIR /app
COPY wa7600-dtcp .
RUN uv sync --locked --no-dev --no-editable

FROM python:3.13-slim

WORKDIR /app
COPY --from=build /app/.venv /app/.venv
ENV PATH=/app/.venv/bin:$PATH

CMD ["wa7600-dtcp", "serve"]
