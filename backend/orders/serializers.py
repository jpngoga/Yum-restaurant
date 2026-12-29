
from django.db import transaction
from rest_framework import serializers
from accounts.models import Customer
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ["id", "menu_item", "quantity", "unit_price", "order"]
        read_only_fields = ["id", "unit_price", "order"]

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError(
                "Quantity must be at least 1."
            )
        return value


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "customer",
            "items",
            "status",
            "total_amount",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "status",
            "total_amount",
            "created_at",
        ]

    customer = serializers.PrimaryKeyRelatedField(
        queryset=Customer.objects.all(),
        required=False,
    )
    def validate(self, attrs):
        request = self.context.get("request")

        if request and (request.user.is_staff or request.user.is_superuser):
            if not attrs.get("customer"):
                raise serializers.ValidationError({
                    "customer": "Staff must select a customer for the order."
                })

        return attrs
    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError(
                "An order must contain at least one item."
            )

        for item in value:
            if not item["menu_item"].is_available:
                raise serializers.ValidationError(
                    f"{item['menu_item'].name} is currently unavailable."
                )

        return value

    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop("items")
        customer = validated_data.pop("customer")

        order = Order.objects.create(customer=customer)

        total = 0

        for item_data in items_data:
            menu_item = item_data["menu_item"]
            quantity = item_data["quantity"]
            unit_price = menu_item.price

            total += unit_price * quantity

            OrderItem.objects.create(
                order=order,
                menu_item=menu_item,
                quantity=quantity,
                unit_price=unit_price,
            )

        order.total_amount = total
        order.save(update_fields=["total_amount"])

        return order