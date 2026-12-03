import os
from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from store.models import Category, Product

User = get_user_model()


CATEGORIES = ["Electronics", "Fashion", "Home & Living", "Beauty", "Sports"]

PRODUCTS = [
    {
        "slug": "wireless-headphones",
        "name": "Wireless Headphones",
        "category": "Electronics",
        "price": "2499.00",
        "compare_at_price": "3499.00",
        "stock": 25,
        "description": "Comfortable over-ear headphones with clear sound and 30 hours of battery life.",
        "image": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=800&q=80",
    },
    {
        "slug": "smart-watch",
        "name": "Smart Watch",
        "category": "Electronics",
        "price": "3999.00",
        "compare_at_price": "4999.00",
        "stock": 18,
        "description": "Track your steps, sleep and workouts. Connects to Android and iPhone.",
        "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=800&q=80",
    },
    {
        "slug": "cotton-t-shirt",
        "name": "Cotton T-Shirt",
        "category": "Fashion",
        "price": "799.00",
        "compare_at_price": "999.00",
        "stock": 50,
        "description": "Soft 100% cotton t-shirt with a relaxed fit. Available in several colours.",
        "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=800&q=80",
    },
    {
        "slug": "running-shoes",
        "name": "Running Shoes",
        "category": "Fashion",
        "price": "2299.00",
        "compare_at_price": None,
        "stock": 30,
        "description": "Lightweight running shoes with a breathable mesh upper and cushioned sole.",
        "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=800&q=80",
    },
    {
        "slug": "ceramic-mug-set",
        "name": "Ceramic Mug Set",
        "category": "Home & Living",
        "price": "899.00",
        "compare_at_price": "1199.00",
        "stock": 40,
        "description": "Set of four handmade ceramic mugs. Dishwasher and microwave safe.",
        "image": "https://images.unsplash.com/photo-1514228742587-6b1558fcca3d?auto=format&fit=crop&w=800&q=80",
    },
    {
        "slug": "desk-lamp",
        "name": "Desk Lamp",
        "category": "Home & Living",
        "price": "1499.00",
        "compare_at_price": "1899.00",
        "stock": 22,
        "description": "Adjustable desk lamp with warm and cool light settings.",
        "image": "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=800&q=80",
    },
    {
        "slug": "face-serum",
        "name": "Vitamin C Face Serum",
        "category": "Beauty",
        "price": "699.00",
        "compare_at_price": None,
        "stock": 35,
        "description": "Brightening serum with vitamin C and hyaluronic acid. 30 ml.",
        "image": "https://images.unsplash.com/photo-1620916566398-39f1143ab7be?auto=format&fit=crop&w=800&q=80",
    },
    {
        "slug": "yoga-mat",
        "name": "Yoga Mat",
        "category": "Sports",
        "price": "1199.00",
        "compare_at_price": "1499.00",
        "stock": 28,
        "description": "Non-slip 6 mm yoga mat with a carry strap. Easy to clean.",
        "image": "https://images.unsplash.com/photo-1601925260368-ae2f83cf8b7f?auto=format&fit=crop&w=800&q=80",
    },
    {
        "slug": "canvas-backpack",
        "name": "Canvas Backpack",
        "category": "Fashion",
        "price": "1899.00",
        "compare_at_price": None,
        "stock": 20,
        "description": "Durable canvas backpack with a padded laptop sleeve and side pockets.",
        "image": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=800&q=80",
    },
    {
        "slug": "bluetooth-speaker",
        "name": "Bluetooth Speaker",
        "category": "Electronics",
        "price": "1799.00",
        "compare_at_price": "2299.00",
        "stock": 16,
        "description": "Portable speaker with rich bass, 12 hours of playtime and splash resistance.",
        "image": "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?auto=format&fit=crop&w=800&q=80",
    },
]


class Command(BaseCommand):
    help = "Create demo categories, products, an admin user and a demo customer."

    def add_arguments(self, parser):
        parser.add_argument(
            "--if-empty",
            action="store_true",
            help="Do nothing when the Product table already has rows.",
        )

    def handle(self, *args, **options):
        if options["if_empty"] and Product.objects.exists():
            self.stdout.write(
                self.style.WARNING("Products already exist; skipping seed.")
            )
            return

        categories = {}
        for name in CATEGORIES:
            category, _ = Category.objects.get_or_create(name=name)
            categories[name] = category

        for item in PRODUCTS:
            Product.objects.update_or_create(
                slug=item["slug"],
                defaults={
                    "category": categories[item["category"]],
                    "name": item["name"],
                    "description": item["description"],
                    "price": Decimal(item["price"]),
                    "compare_at_price": (
                        Decimal(item["compare_at_price"])
                        if item["compare_at_price"]
                        else None
                    ),
                    "stock": item["stock"],
                    "image_url": item["image"],
                    "is_active": True,
                },
            )

        # Demo users are convenient on a local machine but dangerous on a
        # public deployment because their passwords are well known.
        with_demo_users = settings.DEBUG or os.environ.get(
            "SEED_DEMO_USERS", "0"
        ) == "1"

        if with_demo_users:
            admin_user, _ = User.objects.get_or_create(
                username="admin",
                defaults={"email": "admin@verdia.test"},
            )
            admin_user.email = "admin@verdia.test"
            admin_user.is_staff = True
            admin_user.is_superuser = True
            admin_user.is_active = True
            admin_user.set_password("Admin@123")
            admin_user.save()

            customer, _ = User.objects.get_or_create(
                username="demo",
                defaults={"email": "demo@verdia.test"},
            )
            customer.email = "demo@verdia.test"
            customer.set_password("Demo@12345")
            customer.save()

        self.stdout.write(self.style.SUCCESS("Seed data created."))
        if with_demo_users:
            self.stdout.write("  Admin:    admin / Admin@123")
            self.stdout.write("  Customer: demo  / Demo@12345")
        self.stdout.write(f"  Products: {len(PRODUCTS)}")
