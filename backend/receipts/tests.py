from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import Customer
from orders.models import Order
from payments.models import Payment
from .models import Receipt


class ReceiptAPITests(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.customer_user = User.objects.create_user(
            username="customer1",
            password="testpassword123",
        )
        self.customer = Customer.objects.create(
            user=self.customer_user
        )

        self.other_user = User.objects.create_user(
            username="customer2",
            password="testpassword123",
        )
        self.other_customer = Customer.objects.create(
            user=self.other_user
        )

        self.staff_user = User.objects.create_user(
            username="staff1",
            password="testpassword123",
            is_staff=True,
        )

        self.order = Order.objects.create(
            customer=self.customer,
            total_amount=Decimal("25.00"),
        )
        self.other_order = Order.objects.create(
            customer=self.other_customer,
            total_amount=Decimal("40.00"),
        )

        self.payment = Payment.objects.create(
            order=self.order,
            amount=Decimal("25.00"),
            method="CASH",
            status="COMPLETED",
        )
        self.other_payment = Payment.objects.create(
            order=self.other_order,
            amount=Decimal("40.00"),
            method="CARD",
            status="PENDING",
        )

        self.receipt = Receipt.objects.create(
            order=self.order,
            payment=self.payment,
        )
        self.other_receipt = Receipt.objects.create(
            order=self.other_order,
            payment=self.other_payment,
        )

    def test_staff_can_view_all_receipts(self):
        self.client.force_authenticate(user=self.staff_user)

        response = self.client.get("/api/receipts/")

        self.assertEqual(response.status_code, 200)

        returned_ids = {
            receipt["id"] for receipt in response.data
        }

        self.assertIn(self.receipt.id, returned_ids)
        self.assertIn(self.other_receipt.id, returned_ids)

    def test_customer_can_view_own_receipts(self):
        self.client.force_authenticate(user=self.customer_user)

        response = self.client.get("/api/receipts/")

        self.assertEqual(response.status_code, 200)

        returned_ids = {
            receipt["id"] for receipt in response.data
        }

        self.assertIn(self.receipt.id, returned_ids)
        self.assertNotIn(self.other_receipt.id, returned_ids)

    def test_customer_cannot_view_another_customers_receipt(self):
        self.client.force_authenticate(user=self.customer_user)

        response = self.client.get(
            f"/api/receipts/{self.other_receipt.id}/"
        )

        self.assertEqual(response.status_code, 404)

    def test_customer_cannot_create_receipt(self):
        self.client.force_authenticate(user=self.customer_user)

        response = self.client.post(
            "/api/receipts/",
            {
                "order": self.order.id,
                "payment": self.payment.id,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 405)
        self.assertEqual(Receipt.objects.count(), 2)

    def test_staff_cannot_create_receipt_through_read_only_api(self):
        self.client.force_authenticate(user=self.staff_user)

        response = self.client.post(
            "/api/receipts/",
            {
                "order": self.order.id,
                "payment": self.payment.id,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 405)
        self.assertEqual(Receipt.objects.count(), 2)

    def test_anonymous_user_cannot_view_receipts(self):
        response = self.client.get("/api/receipts/")

        self.assertIn(response.status_code, (401, 403))
