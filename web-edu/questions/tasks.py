import requests
from celery import shared_task
from .models import Tag, Answer
from django.core.cache import cache
from django.core.mail import send_mail
from django.conf import settings


@shared_task
def calculate_popular_tags():
    popular_tags = list(Tag.objects.popular().values("id", "name", "questions_count"))

    cache.set(key="popular_tags", value=popular_tags, timeout=600)

    return popular_tags

@shared_task
def notify_question_author(answer_id):
    try:
        answer = Answer.objects.select_related("question__user", "user").get(pk=answer_id)
    except Answer.DoesNotExist:
        return
    
    question_author = answer.question.user

    if not question_author.email:
        return

    send_mail(
        subject=f"Новый ответ на ваш вопрос: {answer.question.title}",
        message=(
            f"Ответ от пользователя {answer.user.username}\n\n"
            f"{answer.content}"
        ),
        from_email=None,
        recipient_list=[question_author.email],
    )

@shared_task
def publish_new_answer(answer_id):
    try:
        answer = Answer.objects.select_related("user").get(pk=answer_id)
    except Answer.DoesNotExist:
        return

    response = requests.post(
        settings.CENTRIFUGO_API_URL,
        headers={
            "X-API-Key": settings.CENTRIFUGO_HTTP_API_KEY,
        },
        json={
            "channel": f"questions:{answer.question_id}",
            "data": {
                "type": "answer_created",
                "answer_id": answer.pk,
                "question_id": answer.question_id,
                "content": answer.content,
                "username": answer.user.username,
            },
        },
        timeout=5,
    )

    response.raise_for_status()

    result = response.json()
    if "error" in result:
        raise RuntimeError(f"Centrifugo publish failed: {result['error']}")