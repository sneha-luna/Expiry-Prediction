from rest_framework import serializers
from .models import Shop


class ShopSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source="owner.name", read_only=True)

    class Meta:
        model = Shop
        fields = ["id", "name", "location", "owner", "owner_name"]
        read_only_fields = ["owner"]
