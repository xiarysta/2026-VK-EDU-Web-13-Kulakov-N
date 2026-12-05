from celery import shared_task
from .models import Tag
from django.core.cache import cache

@shared_task
def calculate_popular_tags():
    popular_tags = list(Tag.objects.popular().values("id", "name", "questions_count"))

    cache.set(key="popular_tags", value=popular_tags, timeout=600)

    return popular_tags

