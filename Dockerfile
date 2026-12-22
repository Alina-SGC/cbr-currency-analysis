FROM python:3.14-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1

# Зависимости нужны для сборщика; clean.py использует только стандартную библиотеку
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# В образ копируется только код: data/ подключается как volume
COPY src/ src/

CMD ["python", "src/clean.py"]
