from django.urls import path
from .views import index, hot, tag, question_detail, ask, search_questions

app_name = "questions"

urlpatterns = [
  path('', index, name="index"),
  path('hot/', hot, name="hot"),
  path('tag/<str:tag_name>/', tag, name="tag_detail"),
  path('question/<int:question_id>/', question_detail, name="question_detail"),
  path('ask/', ask, name="ask"),
  path('search/', search_questions, name="search_questions")

]
