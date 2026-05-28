from django.db import models
from django.conf import settings
from products.models import Product


class Order(models.Model):
    PAYMENT_STATUS = (
        ("Pending", "Pending"),
        ("Success", "Success"),
        ("Failed", "Failed"),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="orders")
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default="Pending")
    payment_id = models.CharField(max_length=150, blank=True)


class OrderItem(models.Model):
    CATEGORY_CHOICES = (
        ("Fresh", "Fresh"),
        ("Expiring Soon", "Expiring Soon"),
        ("Expired", "Expired"),
    )
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    purchase_date = models.DateField(auto_now_add=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="Fresh")
