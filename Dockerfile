FROM python:3.9.2-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
WORKDIR /
COPY src /src
COPY tle /tle
ENV PYTHONUNBUFFERED=1
CMD ["python", "src/main.py"]