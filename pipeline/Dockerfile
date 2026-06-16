FROM python:3.9

WORKDIR /app

COPY . .

# FIX: upgrade pip + disable cache
RUN pip install --upgrade pip && \
    pip install --no-cache-dir pandas requests sqlalchemy psycopg2-binary

CMD ["python", "main.py"]