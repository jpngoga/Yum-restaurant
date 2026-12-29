from django.db import transaction
from accounts.models import Customer
from rest_framework import status, viewsets
from rest_framework.authentication import (
    BasicAuthentication,
    SessionAuthentication,
    TokenAuthentication,
)
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Order, OrderItem
from .serializers import OrderItemSerializer, OrderSerializer


class BaseAuthenticatedViewSet(viewsets.ModelViewSet):
    authentication_classes = [
        TokenAuthentication,
        SessionAuthentication,
        BasicAuthentication,
    ]
    permission_classes = [IsAuthenticated]


class OrderViewSet(BaseAuthenticatedViewSet):
    serializer_class = OrderSerializer

    def get_queryset(self):
        queryset = (
            Order.objects
            .select_related("customer", "customer__user")
            .prefetch_related("items", "items__menu_item")
        )
        user = self.request.user
        if user.is_staff or user.is_superuser:
            return queryset
        return queryset.filter(customer__user=user)

    @transaction.atomic
    def perform_create(self, serializer):
        user = self.request.user

        if user.is_staff or user.is_superuser:
            customer = serializer.validated_data.get("customer")
            serializer.save(customer=customer)
        else:
            customer, _ = Customer.objects.get_or_create(user=user)
            serializer.save(customer=customer)
class OrderItemViewSet(viewsets.ReadOnlyModelViewSet):
    authentication_classes = [
        TokenAuthentication,
        SessionAuthentication,
        BasicAuthentication,
    ]
    permission_classes = [IsAuthenticated]
    serializer_class = OrderItemSerializer

    def get_queryset(self):
        queryset = OrderItem.objects.select_related(
            "order", "menu_item", "order__customer__user"
        )
        user = self.request.user
        if user.is_staff or user.is_superuser:
            return queryset
        return queryset.filter(order__customer__user=user)