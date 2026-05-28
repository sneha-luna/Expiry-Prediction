from rest_framework import serializers
from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    shop_name = serializers.CharField(source="shop.name", read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "category",
            "price",
            "manufacturing_date",
            "expiry_date",
            "storage_type",
            "image",
            "stock_quantity",
            "shop",
            "shop_name",
        ]
