# URL routing for jokes trivia summary endpoint
from django.urls import path
from .views import JokeTriviaView

urlpatterns = [
    path('joke-trivia-summary/', JokeTriviaView.as_view()),
]