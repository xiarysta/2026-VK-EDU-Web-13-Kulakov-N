from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models import F, OuterRef, Subquery, Sum
from django.db.models.functions import Coalesce
from django.utils import timezone

from questions.models import AnswerVote, QuestionVote


def get_best_members():
    User = get_user_model()
    since = timezone.now() - timedelta(days=7)

    question_scores = (
        QuestionVote.objects
        .filter(
            question__user_id=OuterRef("pk"),
            question__created_at__gte=since,
        )
        .order_by()
        .values("question__user_id")
        .annotate(total=Sum("value"))
        .values("total")
    )

    answer_scores = (
        AnswerVote.objects
        .filter(
            answer__user_id=OuterRef("pk"),
            answer__created_at__gte=since,
        )
        .order_by()
        .values("answer__user_id")
        .annotate(total=Sum("value"))
        .values("total")
    )

    best_members = (
        User.objects
        .annotate(
            questions_rating=Coalesce(Subquery(question_scores), 0),
            answers_rating=Coalesce(Subquery(answer_scores), 0),
        )
        .annotate(
            rating=F("questions_rating") + F("answers_rating")
        )
        .order_by("-rating", "id")
        .values("id", "username", "rating")[:10]
    )

    return list(best_members)
