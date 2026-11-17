
FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY import_data.py .

COPY data/ ./data/

CMD ["python", "import_data.py"]
