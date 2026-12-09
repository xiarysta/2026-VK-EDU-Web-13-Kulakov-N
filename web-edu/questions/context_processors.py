from .tasks import calculate_popular_tags
from django.core.cache import cache
from users.tasks import calculate_best_members

def sidebar(request):
    popular_tags = cache.get(key="popular_tags")

    if popular_tags is None:
        popular_tags = calculate_popular_tags()

    best_members = cache.get(key="best_members")

    if best_members is None:
        best_members = calculate_best_members()

    return {
        "popular_tags": popular_tags,
        "best_members": best_members,
    }