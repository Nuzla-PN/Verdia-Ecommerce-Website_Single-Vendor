from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import CartItem, Category, Order, Product

User = get_user_model()


class ShopFlowTests(TestCase):
    """A small set of tests that prove the main customer flow works."""

    def setUp(self):
        self.category = Category.objects.create(name="Electronics")
        self.product = Product.objects.create(
            category=self.category,
            name="Test Headphones",
            description="A product used by the tests.",
            price=Decimal("1000.00"),
            compare_at_price=Decimal("1200.00"),
            stock=10,
        )
        self.customer = User.objects.create_user(
            username="customer",
            email="customer@example.com",
            password="TestPass@123",
        )

    def test_home_page_loads(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Headphones")

    def test_product_list_and_search(self):
        response = self.client.get(reverse("product_list"), {"q": "headphones"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Headphones")

    def test_product_detail_loads(self):
        response = self.client.get(self.product.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Headphones")

    def test_register_and_login(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newuser",
                "email": "newuser@example.com",
                "password1": "StrongPass@123",
                "password2": "StrongPass@123",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="newuser").exists())

        self.client.logout()
        response = self.client.post(
            reverse("login"),
            {"username": "newuser", "password": "StrongPass@123"},
        )
        self.assertEqual(response.status_code, 302)

    def test_add_to_cart_requires_login(self):
        response = self.client.post(reverse("add_to_cart", args=[self.product.id]))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_full_checkout_flow(self):
        self.client.login(username="customer", password="TestPass@123")

        response = self.client.post(
            reverse("add_to_cart", args=[self.product.id]),
            {"quantity": 2},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(CartItem.objects.get().quantity, 2)

        response = self.client.get(reverse("cart"))
        self.assertContains(response, "Test Headphones")

        response = self.client.post(
            reverse("checkout"),
            {
                "full_name": "Test Customer",
                "email": "customer@example.com",
                "phone": "9999999999",
                "address": "1 Test Street",
                "city": "Pune",
                "state": "Maharashtra",
                "zip_code": "411001",
            },
        )
        self.assertEqual(response.status_code, 302)

        order = Order.objects.get()
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.items.first().quantity, 2)
        # Subtotal 2000 is above the free-shipping threshold, plus 5% tax.
        self.assertEqual(order.total, Decimal("2100.00"))
        self.assertEqual(CartItem.objects.count(), 0)

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 8)

        response = self.client.get(reverse("order_history"))
        self.assertContains(response, order.order_number)

    def test_dashboard_is_staff_only(self):
        self.client.login(username="customer", password="TestPass@123")
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 403)

        staff = User.objects.create_user(
            username="staff",
            password="StaffPass@123",
            is_staff=True,
        )
        self.client.login(username="staff", password="StaffPass@123")
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
