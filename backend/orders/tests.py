from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import Customer
from menu.models import Category, MenuItem
from orders.models import Order, OrderItem


class OrderAPITests(TestCase):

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

        self.category = Category.objects.create(
            name="Test Drinks"
        )
        self.menu_item = MenuItem.objects.create(
            category=self.category,
            name="Test Latte",
            price=Decimal("4.50"),
            is_available=True,
        )

    def test_customer_can_create_order(self):
        self.client.force_authenticate(user=self.customer_user)

        response = self.client.post(
            "/api/orders/",
            {
                "items": [
                    {
                        "menu_item": self.menu_item.id,
                        "quantity": 2,
                    }
                ]
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Order.objects.count(), 1)

        order = Order.objects.get()

        self.assertEqual(order.customer, self.customer)
        self.assertEqual(order.total_amount, Decimal("9.00"))
        self.assertEqual(order.status, "PENDING")
        self.assertEqual(order.items.count(), 1)

    def test_customer_cannot_create_order_for_another_customer(self):
        self.client.force_authenticate(user=self.customer_user)

        response = self.client.post(
            "/api/orders/",
            {
                "customer": self.other_customer.id,
                "items": [
                    {
                        "menu_item": self.menu_item.id,
                        "quantity": 1,
                    }
                ],
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        order = Order.objects.get()

        self.assertEqual(order.customer, self.customer)
        self.assertNotEqual(order.customer, self.other_customer)
    def test_customer_can_only_see_own_orders(self):
        own_order = Order.objects.create(
            customer=self.customer
        )
        other_order = Order.objects.create(
            customer=self.other_customer
        )

        self.client.force_authenticate(user=self.customer_user)

        response = self.client.get("/api/orders/")

        self.assertEqual(response.status_code, 200)

        returned_ids = {
            order["id"] for order in response.data
        }

        self.assertIn(own_order.id, returned_ids)
        self.assertNotIn(other_order.id, returned_ids)

    def test_staff_can_see_all_orders(self):
        first_order = Order.objects.create(
            customer=self.customer
        )
        second_order = Order.objects.create(
            customer=self.other_customer
        )

        self.client.force_authenticate(user=self.staff_user)

        response = self.client.get("/api/orders/")

        self.assertEqual(response.status_code, 200)

        returned_ids = {
            order["id"] for order in response.data
        }

        self.assertIn(first_order.id, returned_ids)
        self.assertIn(second_order.id, returned_ids)

    def test_staff_must_select_customer(self):
        self.client.force_authenticate(user=self.staff_user)

        response = self.client.post(
            "/api/orders/",
            {
                "items": [
                    {
                        "menu_item": self.menu_item.id,
                        "quantity": 1,
                    }
                ]
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Order.objects.count(), 0)

    def test_empty_order_is_rejected(self):
        self.client.force_authenticate(user=self.customer_user)

        response = self.client.post(
            "/api/orders/",
            {"items": []},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Order.objects.count(), 0)

    def test_unavailable_menu_item_is_rejected(self):
        self.menu_item.is_available = False
        self.menu_item.save(update_fields=["is_available"])

        self.client.force_authenticate(user=self.customer_user)

        response = self.client.post(
            "/api/orders/",
            {
                "items": [
                    {
                        "menu_item": self.menu_item.id,
                        "quantity": 1,
                    }
                ]
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Order.objects.count(), 0)
