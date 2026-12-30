from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import Customer
from orders.models import Order
from kitchen.models import KitchenOrder


class KitchenOrderAPITests(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.staff_user = User.objects.create_user(
            username="kitchen_admin",
            password="testpassword123",
            is_staff=True,
        )

        self.customer_user = User.objects.create_user(
            username="kitchen_customer",
            password="testpassword123",
        )

        self.customer = Customer.objects.create(
            user=self.customer_user
        )

        self.order = Order.objects.create(
            customer=self.customer
        )

        self.kitchen_order = KitchenOrder.objects.create(
            order=self.order
        )

    def test_kitchen_order_defaults_to_received(self):
        self.assertEqual(
            self.kitchen_order.status,
            "RECEIVED",
        )

    def test_staff_can_view_kitchen_orders(self):
        self.client.force_authenticate(user=self.staff_user)

        response = self.client.get("/api/kitchen/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_customer_cannot_view_kitchen_orders(self):
        self.client.force_authenticate(user=self.customer_user)

        response = self.client.get("/api/kitchen/")

        self.assertEqual(response.status_code, 403)

    def test_unauthenticated_user_cannot_view_kitchen_orders(self):
        response = self.client.get("/api/kitchen/")

        self.assertIn(response.status_code, [401, 403])

    def test_staff_can_update_kitchen_status(self):
        self.client.force_authenticate(user=self.staff_user)

        response = self.client.patch(
            f"/api/kitchen/{self.kitchen_order.id}/",
            {"status": "PREPARING"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        self.kitchen_order.refresh_from_db()

        self.assertEqual(
            self.kitchen_order.status,
            "PREPARING",
        )

    def test_customer_cannot_update_kitchen_status(self):
        self.client.force_authenticate(user=self.customer_user)

        response = self.client.patch(
            f"/api/kitchen/{self.kitchen_order.id}/",
            {"status": "PREPARING"},
            format="json",
        )

        self.assertEqual(response.status_code, 403)

        self.kitchen_order.refresh_from_db()

        self.assertEqual(
            self.kitchen_order.status,
            "RECEIVED",
        )
