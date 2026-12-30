from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from inventory.models import Ingredient, StockMovement


class InventoryAPITests(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.staff_user = User.objects.create_user(
            username="inventory_staff",
            password="testpassword123",
            is_staff=True,
        )

        self.customer_user = User.objects.create_user(
            username="inventory_customer",
            password="testpassword123",
        )

        self.ingredient = Ingredient.objects.create(
            name="Rice",
            quantity=Decimal("50.00"),
            unit="kg",
            low_stock_threshold=Decimal("5.00"),
        )

        self.movement = StockMovement.objects.create(
            ingredient=self.ingredient,
            quantity=Decimal("10.00"),
            movement_type="IN",
        )

    def test_staff_can_view_ingredients(self):
        self.client.force_authenticate(user=self.staff_user)

        response = self.client.get("/api/ingredients/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_staff_can_create_ingredient(self):
        self.client.force_authenticate(user=self.staff_user)

        response = self.client.post(
            "/api/ingredients/",
            {
                "name": "Sugar",
                "quantity": "20.00",
                "unit": "kg",
                "low_stock_threshold": "5.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            Ingredient.objects.filter(name="Sugar").exists()
        )

    def test_staff_can_view_stock_movements(self):
        self.client.force_authenticate(user=self.staff_user)

        response = self.client.get("/api/stock-movements/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_staff_can_create_stock_movement(self):
        self.client.force_authenticate(user=self.staff_user)

        response = self.client.post(
            "/api/stock-movements/",
            {
                "ingredient": self.ingredient.id,
                "quantity": "5.00",
                "movement_type": "OUT",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(StockMovement.objects.count(), 2)

    def test_customer_cannot_access_inventory(self):
        self.client.force_authenticate(user=self.customer_user)

        for endpoint in ("/api/ingredients/", "/api/stock-movements/"):
            response = self.client.get(endpoint)
            self.assertEqual(response.status_code, 403)

    def test_anonymous_user_cannot_access_inventory(self):
        for endpoint in ("/api/ingredients/", "/api/stock-movements/"):
            response = self.client.get(endpoint)
            self.assertIn(response.status_code, (401, 403))