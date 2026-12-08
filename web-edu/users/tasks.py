from celery import shared_task
from django.core.cache import cache
from users.selectors import get_best_members

@shared_task
def calculate_best_members():
    best_members = get_best_members()

    cache.set(key="best_members", value=best_members, timeout=600)

    return best_members