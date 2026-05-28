from django.urls import path
from .views import SignUpAPIView, LoginAPIView, ProfileUpdateAPIView


urlpatterns = [
    path("auth/signup", SignUpAPIView.as_view()),
    path("auth/login", LoginAPIView.as_view()),
    path("profile/update", ProfileUpdateAPIView.as_view()),
]
