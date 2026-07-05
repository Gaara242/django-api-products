from rest_framework import serializers
from .models import Product
import re


class ProductListSerializer(serializers.ModelSerializer):
    owner_username = serializers.CharField(source='owner.username', read_only=True)

    class Meta:
        model = Product
        fields = ["id", "name", "price", "owner_username", "created_at"]
        read_only_fields = ["id", "created_at"]


class ProductSerializer(serializers.ModelSerializer):
    owner_username = serializers.CharField(source='owner.username', read_only=True)

    class Meta:
        model = Product
        fields = ["id", "name", "description", "price", "owner_username", "quantity", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Le nom du produit est obligatoire.")
        if len(value.strip()) > 200:
            raise serializers.ValidationError("Le nom du produit ne peut pas dépasser 200 caractères.")
        return value.strip()

    def validate_description(self, value):
        if value and len(value) > 2000:
            raise serializers.ValidationError("La description ne peut pas dépasser 2000 caractères.")
        return value

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Le prix doit être supérieur à 0.")
        if value > 1000000:
            raise serializers.ValidationError("Le prix ne peut pas dépasser 1,000,000.")
        return value

    def validate_quantity(self, value):
        if value < 0:
            raise serializers.ValidationError("La quantité ne peut pas être négative.")
        if value > 1000000:
            raise serializers.ValidationError("La quantité ne peut pas dépasser 1,000,000.")
        return value