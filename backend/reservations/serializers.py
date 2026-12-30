from rest_framework import serializers

from accounts.models import Customer
from .models import Reservation


class ReservationSerializer(serializers.ModelSerializer):
    customer = serializers.PrimaryKeyRelatedField(
        queryset=Customer.objects.all(),
        required=True,
    )

    class Meta:
        model = Reservation
        fields = "__all__"

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get("request")

        if request and request.user.is_authenticated:
            if not (request.user.is_staff or request.user.is_superuser):
                fields["customer"].read_only = True
                fields["status"].read_only = True

        return fields
