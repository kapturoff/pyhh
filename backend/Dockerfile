FROM python:3.12-slim

WORKDIR /app

ENV PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

RUN mkdir -p /app/tmp
ENV TMPDIR=/app/tmp

CMD ["uvicorn", "app.main:application", "--host", "0.0.0.0", "--port", "8000"]
