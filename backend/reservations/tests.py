
from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import Customer
from reservations.models import Reservation


class ReservationAPITests(TestCase):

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

        self.reservation_data = {
            "customer_name": "Customer One",
            "phone": "0780000000",
            "reservation_date": "2027-01-15",
            "reservation_time": "18:00:00",
            "number_of_guests": 3,
            "special_requests": "Window table",
        }

    def test_customer_can_create_own_reservation(self):
        self.client.force_authenticate(user=self.customer_user)

        response = self.client.post(
            "/api/reservations/",
            self.reservation_data,
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        reservation = Reservation.objects.get()

        self.assertEqual(reservation.customer, self.customer)
        self.assertEqual(reservation.status, "PENDING")

    def test_customer_cannot_create_reservation_for_another_customer(self):
        self.client.force_authenticate(user=self.customer_user)

        data = {
            **self.reservation_data,
            "customer": self.other_customer.id,
        }

        response = self.client.post(
            "/api/reservations/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        reservation = Reservation.objects.get()

        self.assertEqual(reservation.customer, self.customer)
        self.assertNotEqual(
            reservation.customer,
            self.other_customer,
        )

    def test_customer_can_only_see_own_reservations(self):
        own_reservation = Reservation.objects.create(
            customer=self.customer,
            **self.reservation_data,
        )

        other_reservation = Reservation.objects.create(
            customer=self.other_customer,
            **self.reservation_data,
        )

        self.client.force_authenticate(user=self.customer_user)

        response = self.client.get("/api/reservations/")

        self.assertEqual(response.status_code, 200)

        returned_ids = {
            item["id"] for item in response.data
        }

        self.assertIn(own_reservation.id, returned_ids)
        self.assertNotIn(other_reservation.id, returned_ids)

    def test_customer_cannot_retrieve_another_customers_reservation(self):
        reservation = Reservation.objects.create(
            customer=self.other_customer,
            **self.reservation_data,
        )

        self.client.force_authenticate(user=self.customer_user)

        response = self.client.get(
            f"/api/reservations/{reservation.id}/"
        )

        self.assertEqual(response.status_code, 404)

    def test_staff_can_see_all_reservations(self):
        first = Reservation.objects.create(
            customer=self.customer,
            **self.reservation_data,
        )

        second = Reservation.objects.create(
            customer=self.other_customer,
            **self.reservation_data,
        )

        self.client.force_authenticate(user=self.staff_user)

        response = self.client.get("/api/reservations/")

        self.assertEqual(response.status_code, 200)

        returned_ids = {
            item["id"] for item in response.data
        }

        self.assertIn(first.id, returned_ids)
        self.assertIn(second.id, returned_ids)

    def test_staff_can_create_reservation_for_selected_customer(self):
        self.client.force_authenticate(user=self.staff_user)

        data = {
            **self.reservation_data,
            "customer": self.other_customer.id,
        }

        response = self.client.post(
            "/api/reservations/",
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        reservation = Reservation.objects.get()

        self.assertEqual(reservation.customer, self.other_customer)

    def test_staff_must_select_customer(self):
        self.client.force_authenticate(user=self.staff_user)

        response = self.client.post(
            "/api/reservations/",
            self.reservation_data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Reservation.objects.count(), 0)

    def test_anonymous_user_cannot_access_reservations(self):
        response = self.client.get("/api/reservations/")

        self.assertIn(response.status_code, [401, 403])

    def test_customer_cannot_change_reservation_status(self):
        reservation = Reservation.objects.create(
            customer=self.customer,
            customer_name="Customer One",
            phone="0780000000",
            reservation_date="2027-01-15",
            reservation_time="18:00:00",
            number_of_guests=3,
            status="PENDING",
        )

        self.client.force_authenticate(user=self.customer_user)

        response = self.client.patch(
            f"/api/reservations/{reservation.id}/",
            {"status": "CONFIRMED"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        reservation.refresh_from_db()
        self.assertEqual(reservation.status, "PENDING")