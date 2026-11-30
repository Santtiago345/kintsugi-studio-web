from rest_framework import serializers

from .models import Product, StockMovement, StockMovementType


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "sku",
            "unit",
            "cost",
            "price",
            "stock",
            "minimum_stock",
            "notes",
            "is_active",
        ]
        read_only_fields = ["id", "stock"]


class StockMovementSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    movement_type_label = serializers.CharField(
        source="get_movement_type_display",
        read_only=True,
    )

    class Meta:
        model = StockMovement
        fields = [
            "id",
            "product",
            "product_name",
            "movement_type",
            "movement_type_label",
            "quantity",
            "notes",
            "created_at",
        ]


class StockMovementCreateSerializer(serializers.Serializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())
    movement_type = serializers.ChoiceField(choices=StockMovementType.choices)
    quantity = serializers.IntegerField(min_value=1)
    notes = serializers.CharField(max_length=200, required=False, allow_blank=True)
