from django.urls import path
from .views import OrderAPIView, PaymentVerifyAPIView


urlpatterns = [
    path("orders/", OrderAPIView.as_view()),
    path("orders/verify-payment/", PaymentVerifyAPIView.as_view()),
]
