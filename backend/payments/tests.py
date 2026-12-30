from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import Customer
from orders.models import Order
from payments.models import Payment


class PaymentAPITests(TestCase):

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

    def test_staff_can_view_all_payments(self):
        self.client.force_authenticate(user=self.staff_user)

        response = self.client.get("/api/payments/")

        self.assertEqual(response.status_code, 200)

        returned_ids = {
            payment["id"] for payment in response.data
        }

        self.assertIn(self.payment.id, returned_ids)
        self.assertIn(self.other_payment.id, returned_ids)

    def test_staff_can_create_payment(self):
        self.client.force_authenticate(user=self.staff_user)

        response = self.client.post(
            "/api/payments/",
            {
                "order": self.order.id,
                "amount": "15.00",
                "method": "MOBILE_MONEY",
                "status": "PENDING",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Payment.objects.count(), 3)

        payment = Payment.objects.latest("id")

        self.assertEqual(payment.order, self.order)
        self.assertEqual(payment.amount, Decimal("15.00"))
        self.assertEqual(payment.method, "MOBILE_MONEY")

    def test_customer_cannot_view_payments(self):
        self.client.force_authenticate(user=self.customer_user)

        response = self.client.get("/api/payments/")

        self.assertEqual(response.status_code, 403)

    def test_customer_cannot_create_payment(self):
        self.client.force_authenticate(user=self.customer_user)

        response = self.client.post(
            "/api/payments/",
            {
                "order": self.order.id,
                "amount": "25.00",
                "method": "CASH",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Payment.objects.count(), 2)

    def test_anonymous_user_cannot_view_payments(self):
        response = self.client.get("/api/payments/")

        self.assertIn(response.status_code, (401, 403))

    def test_invalid_payment_method_is_rejected(self):
        self.client.force_authenticate(user=self.staff_user)

        response = self.client.post(
            "/api/payments/",
            {
                "order": self.order.id,
                "amount": "25.00",
                "method": "BITCOIN",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Payment.objects.count(), 2)

    def test_staff_can_update_payment_status(self):
        self.client.force_authenticate(user=self.staff_user)

        response = self.client.patch(
            f"/api/payments/{self.payment.id}/",
            {"status": "REFUNDED"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        self.payment.refresh_from_db()
        self.assertEqual(self.payment.status, "REFUNDED")