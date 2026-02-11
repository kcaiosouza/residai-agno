FROM python:3.12-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

COPY requirements.txt ./
RUN uv pip install --system --no-cache -r requirements.txt

COPY . .

CMD [ "python3", "app.py" ]