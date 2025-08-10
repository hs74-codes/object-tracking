FROM python:3.10-slim

WORKDIR /app

# system deps for opencv and deeper libs
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential ffmpeg git wget libgl1 libglib2.0-0 && \
    rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# copy entire repo
COPY . /app

EXPOSE 5000

CMD ["python", "backend/main.py"]
