from django.db import models
from shops.models import Shop


class Product(models.Model):
    STORAGE_TYPES = (
        ("fridge", "Fridge"),
        ("freezer", "Freezer"),
        ("room_temperature", "Room Temperature"),
    )
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    manufacturing_date = models.DateField()
    expiry_date = models.DateField()
    storage_type = models.CharField(max_length=30, choices=STORAGE_TYPES)
    image = models.URLField(blank=True)
    stock_quantity = models.PositiveIntegerField(default=0)
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name="products")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
