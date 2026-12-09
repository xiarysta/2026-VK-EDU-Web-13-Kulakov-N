FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY web-edu .
COPY conf/gunicorn.py /etc/gunicorn.conf.py

EXPOSE 8000

CMD ["sh", "-c", "python manage.py collectstatic --noinput && exec gunicorn --config /etc/gunicorn.conf.py --bind 0.0.0.0:8000"]
