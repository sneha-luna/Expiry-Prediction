from django.urls import path
from .views import RecipeChatbotAPIView

urlpatterns = [
    path("chatbot/", RecipeChatbotAPIView.as_view()),
]
