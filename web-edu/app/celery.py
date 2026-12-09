import os
from celery import Celery

# Этот файл связывает Celery с Django-проектом

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "app.settings")         # где искать настройки

app = Celery("whyandwhat")
app.config_from_object("django.conf:settings", namespace="CELERY")      # подключаем настройки Django к app
app.autodiscover_tasks()        # Ищем файлы tasks.py во всех наших приложениях