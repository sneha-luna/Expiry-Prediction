from django.urls import path
from .views import NotificationAPIView, ExpiringItemsAPIView

urlpatterns = [
    path("notifications/", NotificationAPIView.as_view()),
    path("notifications/expiring-items/", ExpiringItemsAPIView.as_view()),
]
