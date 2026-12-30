from rest_framework import viewsets
from rest_framework.authentication import (
    BasicAuthentication,
    SessionAuthentication,
    TokenAuthentication,
)
from rest_framework.permissions import IsAuthenticated

from accounts.models import Customer
from .models import Reservation
from .serializers import ReservationSerializer


class ReservationViewSet(viewsets.ModelViewSet):
    authentication_classes = [
        TokenAuthentication,
        SessionAuthentication,
        BasicAuthentication,
    ]
    permission_classes = [IsAuthenticated]
    serializer_class = ReservationSerializer

    def get_queryset(self):
        queryset = Reservation.objects.select_related(
            "customer",
            "customer__user",
        )

        user = self.request.user

        if user.is_staff or user.is_superuser:
            return queryset

        return queryset.filter(customer__user=user)

    def perform_create(self, serializer):
        user = self.request.user

        if user.is_staff or user.is_superuser:
            serializer.save()
        else:
            customer, _ = Customer.objects.get_or_create(user=user)
            serializer.save(customer=customer)
