# Building Verdia From Scratch — A Beginner's Guide

This guide explains **how the whole project works**, file by file, and **how to
build it yourself** in the same order. It assumes you know:

- basic Python (variables, functions, classes, `if`, `for`)
- basic HTML and CSS
- how to open a terminal and run a command

It does **not** assume any Django knowledge.

> Read this next to the code. Every section points at a real file in this
> project. Type the code yourself instead of copy-pasting — you learn far more.

---

## Table of contents

1. [The big picture](#1-the-big-picture)
2. [Set up your computer](#2-set-up-your-computer)
3. [How Django thinks: the request/response cycle](#3-how-django-thinks-the-requestresponse-cycle)
4. [Project vs app](#4-project-vs-app)
5. [Settings: the control panel](#5-settings-the-control-panel)
6. [Models: describing your data](#6-models-describing-your-data)
7. [Migrations: turning models into tables](#7-migrations-turning-models-into-tables)
8. [The Django admin: your product manager](#8-the-django-admin-your-product-manager)
9. [URLs: matching a web address to code](#9-urls-matching-a-web-address-to-code)
10. [Views: the code behind each page](#10-views-the-code-behind-each-page)
11. [Templates: turning data into HTML](#11-templates-turning-data-into-html)
12. [Forms: safe input from users](#12-forms-safe-input-from-users)
13. [Login and registration](#13-login-and-registration)
14. [The cart and the maths of money](#14-the-cart-and-the-maths-of-money)
15. [Checkout: the most important view](#15-checkout-the-most-important-view)
16. [The context processor: values on every page](#16-the-context-processor-values-on-every-page)
17. [Static files and uploaded images](#17-static-files-and-uploaded-images)
18. [Tests: proof that it works](#18-tests-proof-that-it-works)
19. [Build order checklist](#19-build-order-checklist)
20. [Common errors and what they mean](#20-common-errors-and-what-they-mean)
21. [Exercises to level up](#21-exercises-to-level-up)
22. [Going to production](#22-going-to-production)

---

## 1. The big picture

We are building a shop with **two kinds of users**:

```
                 +-----------------------+
                 |        VERDIA         |
                 +-----------------------+
                    |               |
        (shop owner / admin)   (customers)
                    |               |
          adds products       browse products
          sees orders         add to cart
          updates status      checkout
                    |               |
                    +-------+-------+
                            |
                     PostgreSQL database
```

There is **one seller**: the person running the site. They do not "register as
a seller" — they log into Django's built-in admin.

The pages a customer sees:

```
/                         Home (categories + featured products)
/shop/                    All products (search, sort, pages)
/shop/category/<slug>/    One category
/product/<slug>/          One product
/cart/                    Cart
/checkout/                Shipping form
/order/success/<number>/  "Thank you" page
/orders/                  My order history
/orders/<id>/             One order
/register/  /login/  /logout/
/dashboard/               Staff-only summary
/admin/                   Django admin
```

### Why these technologies?

| Choice | Reason |
|--------|--------|
| Django | Batteries included: admin, auth, forms, ORM all built in |
| PostgreSQL | A real database server: production-ready and what most Django shops use |
| Server-rendered templates | You already know HTML; Django fills in the data |
| Bootstrap 5 (CDN) | Good-looking pages without writing much CSS |
| No payment gateway | We simulate checkout; payments are a separate topic |

---

## 2. Set up your computer

### 2.1 Install Python

Install **Python 3.10 or newer** from <https://www.python.org/downloads/>.
On Windows, tick **“Add Python to PATH”** during installation.

Check it worked:

```bash
python --version
```

If `python` does not work but `py` does, use `py` everywhere below.

### 2.2 Create the project folder and a virtual environment

A **virtual environment** is a private box of Python packages for this project,
so different projects cannot break each other.

```bash
mkdir verdia-single-vendor
cd verdia-single-vendor

python -m venv .venv
```

Activate it:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# Windows Command Prompt
.venv\Scripts\activate.bat

# macOS / Linux
source .venv/bin/activate
```

Your prompt should now start with `(.venv)`.

> If PowerShell blocks the activation script, run this once:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 2.3 Install Django, Pillow and the PostgreSQL driver

```bash
pip install "Django>=5.2,<7.0" Pillow "psycopg[binary]>=3.2" python-dotenv
```

- **Django** is the web framework.
- **Pillow** lets Django handle uploaded images (`ImageField`).
- **psycopg** is the driver that lets Django talk to PostgreSQL.
- **python-dotenv** loads database credentials from `.env`.

Save the versions:

```bash
pip freeze > requirements.txt
```

### 2.4 Set up PostgreSQL

Install PostgreSQL 16 or newer from
<https://www.postgresql.org/download/windows/>. You do **not** need to create a
database by hand: the project includes a setup script.

```powershell
# First time only
powershell -ExecutionPolicy Bypass -File scripts\setup_postgres.ps1

# Every later session (before runserver)
powershell -ExecutionPolicy Bypass -File scripts\start_postgres.ps1
```

The script creates a private cluster in `.pgdata/`, starts it on port **5433**,
creates the `verdia_db` database and `verdia_user` role, and writes `.env`.
It does not touch any other PostgreSQL server on the machine.

If you prefer your own server, create the objects manually:

```sql
CREATE USER verdia_user WITH PASSWORD 'verdia123' CREATEDB;
CREATE DATABASE verdia_db OWNER verdia_user;
GRANT ALL ON SCHEMA public TO verdia_user;
```

Then copy `.env.example` to `.env` and change `DB_HOST`, `DB_PORT`, `DB_NAME`,
`DB_USER` and `DB_PASSWORD` to match.

### 2.5 Create the project and the app

```bash
django-admin startproject config .
python manage.py startapp store
```

> If `django-admin` is not found, use `python -m django startproject config .`

The dot at the end of `startproject config .` means “create the files in the
current folder”, not in a nested folder. You now have:

```
manage.py
config/          <- the project
store/           <- the app
```

---

## 3. How Django thinks: the request/response cycle

When a browser asks for a page, this happens:

```
Browser
  |  GET /product/bluetooth-speaker/
  v
URL dispatcher (config/urls.py -> store/urls.py)
  |  "this matches views.product_detail, slug='bluetooth-speaker'"
  v
View (store/views.py -> product_detail)
  |  asks the database for the product
  v
Model (store/models.py -> Product)
  |  returns a Python object
  v
Template (templates/store/product_detail.html)
  |  fills HTML with the product data
  v
HTTP response (HTML)
  |
  v
Browser renders the page
```

Four pieces, always in this order:

1. **URL** — which address?
2. **View** — what should happen?
3. **Model** — what data is needed?
4. **Template** — what HTML goes back?

Keep this diagram in your head. Every page in this project is those four steps.

---

## 4. Project vs app

Beginners confuse these two words.

- A **project** is the whole website. Here it is called `config`.
  It holds `settings.py` and the root `urls.py`.
- An **app** is one feature area. Here it is `store`.
  A project can contain many apps (`store`, `blog`, `accounts`, ...).

Django already gives us apps: `admin`, `auth`, `sessions`, `messages`,
`staticfiles`. We only write our own code in `store`.

The important setting that connects them is in `config/settings.py`:

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "store",                     # <-- our app
]
```

Forgetting to add `"store"` here is the cause of many “table not found” and
“template not found” errors.

---

## 5. Settings: the control panel

Open `config/settings.py`. The lines that matter most for this project:

### 5.1 Database

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("DB_NAME", "verdia_db"),
        "USER": os.environ.get("DB_USER", "verdia_user"),
        "PASSWORD": os.environ.get("DB_PASSWORD", "verdia123"),
        "HOST": os.environ.get("DB_HOST", "127.0.0.1"),
        "PORT": os.environ.get("DB_PORT", "5433"),
        "CONN_MAX_AGE": 60,
    }
}
```

`BASE_DIR` is the folder containing `manage.py`. The credentials are read from
`.env` (loaded with `python-dotenv`), so they are not committed to Git. The
defaults match the local cluster created by `scripts\setup_postgres.ps1` on
port **5433**. The database is a real server process, not a file: start it with
`scripts\start_postgres.ps1` before running Django.

### 5.2 Templates

```python
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "store.context_processors.store_extras",   # ours
            ],
        },
    },
]
```

`DIRS` tells Django to look in the top-level `templates/` folder.
The last context processor is ours; we will explain it in section 16.

### 5.3 Static and media files

```python
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
```

- **Static** = files we write: CSS, our own JS, logos.
- **Media** = files users upload: product photos.

### 5.4 Login behaviour

```python
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "home"
```

`LOGIN_URL = "login"` means: when a view is protected with `@login_required`
and the visitor is not logged in, send them to the URL named `login`.

### 5.5 Shop rules

```python
SHIPPING_FEE = 49          # rupees
FREE_SHIPPING_ABOVE = 999  # rupees
TAX_RATE = 0.05            # 5% GST
```

These live in **one place**. Change `FREE_SHIPPING_ABOVE` to `1499` and the
whole shop (cart, checkout, footer) follows automatically.

### 5.6 Messages

```python
MESSAGE_TAGS = {
    messages.SUCCESS: "success",
    messages.ERROR: "danger",
    ...
}
```

Django's message levels (`success`, `error`) are mapped to Bootstrap alert
classes (`alert-success`, `alert-danger`). This is why
`messages.success(request, "Added to cart")` shows a green box.

---

## 6. Models: describing your data

A **model** is a Python class that becomes a database table. Each attribute
becomes a column. Each object becomes a row.

Open `store/models.py`. There are five models.

### 6.1 Category

```python
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("product_list_by_category", args=[self.slug])

    def __str__(self):
        return self.name
```

- `CharField` = short text, `SlugField` = URL-friendly text (`Home & Living`
  becomes `home-living`).
- `unique=True` stops two categories having the same name or slug.
- `auto_now_add=True` sets the value once, when the row is created.
- `save()` is overridden so the slug is generated automatically.
- `__str__` controls how the object appears in the admin and the shell.
- `get_absolute_url()` means “where is this object's page?”. Django uses it in
  the admin (“View on site”) and we use it in templates.

### 6.2 Product

```python
class Product(models.Model):
    category = models.ForeignKey(Category, related_name="products",
                                 on_delete=models.PROTECT)
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2, ...)
    compare_at_price = models.DecimalField(..., blank=True, null=True)
    stock = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to="products/", blank=True)
    image_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

Key ideas:

- **`ForeignKey`** = “many products belong to one category”. `related_name`
  lets us write `category.products.all()`.
- **`on_delete=PROTECT`** = you cannot delete a category that still has
  products. This prevents broken data.
- **`DecimalField`** is used for money, **never `FloatField`**. Floats cannot
  store `0.10` exactly; decimals can. `max_digits=10, decimal_places=2` allows
  values like `99999999.99`.
- **`image` + `image_url`** — the owner can upload a file *or* paste a link.
  `get_image_url()` picks whichever exists:

```python
def get_image_url(self):
    if self.image:
        return self.image.url
    if self.image_url:
        return self.image_url
    return "https://placehold.co/600x600?text=Verdia"
```

- **`discount_percent`** is a computed property (no column in the database):

```python
@property
def discount_percent(self):
    if self.compare_at_price and self.compare_at_price > self.price:
        return round((self.compare_at_price - self.price)
                     / self.compare_at_price * 100)
    return 0
```

- **Slug uniqueness** — two products can have the same name, so the `save()`
  method adds a number: `coffee-mug`, `coffee-mug-2`, ...

### 6.3 CartItem

```python
class CartItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,
                             related_name="cart_items",
                             on_delete=models.CASCADE)
    product = models.ForeignKey(Product, related_name="cart_items",
                                on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "product"],
                                    name="unique_cart_item_per_user")
        ]

    @property
    def line_total(self):
        return self.product.price * self.quantity
```

- The cart is stored in the **database**, not in a session. That means it
  survives a logout/login and works on any device.
- The **unique constraint** guarantees one row per user + product. Adding the
  same product again increases `quantity` instead of creating a duplicate.
- `settings.AUTH_USER_MODEL` is the correct way to point at the user model
  (Django allows swapping it, so never hard-code `User`).

### 6.4 Order and OrderItem

```python
class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,
                             related_name="orders",
                             on_delete=models.CASCADE)
    order_number = models.CharField(max_length=20, unique=True, blank=True)

    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.TextField()
    city = models.CharField(max_length=80)
    state = models.CharField(max_length=80)
    zip_code = models.CharField(max_length=12)

    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES,
                              default="placed")
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = "ORD-" + uuid4().hex[:8].upper()
        super().save(*args, **kwargs)
```

```python
class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items",
                              on_delete=models.CASCADE)
    product = models.ForeignKey(Product, related_name="order_items",
                                on_delete=models.SET_NULL,
                                null=True, blank=True)
    product_name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
```

Two very important design decisions:

1. **The address is copied into the order.** If the customer later edits their
   profile address, old orders still show where they were actually shipped.
2. **`product_name` and `price` are copied into `OrderItem`.** If the owner
   renames or re-prices a product, or even deletes it, the old order still shows
   exactly what was bought and at what price. `SET_NULL` lets the product be
   deleted without deleting the order line.

This idea is called a **snapshot**. Real shops do this. It is one of the first
“professional” habits worth learning.

---

## 7. Migrations: turning models into tables

A **migration** is a Python file describing a database change. Django writes it
for you; you apply it.

```bash
python manage.py makemigrations   # create migration files from model changes
python manage.py migrate          # run them against the database
```

`store/migrations/0001_initial.py` is the result of the first
`makemigrations`. It contains the SQL to create all five tables.

Rules to remember:

- **Change a model → run `makemigrations` then `migrate`.**
- Never edit the database by hand while learning.
- Migration files are part of your code; keep them.
- If something goes badly wrong in development, reset the data with
  `python manage.py flush --noinput`, or drop and recreate `verdia_db`, then
  `migrate` + `seed_products` again. **Never do this in production** — you would
  lose data.

Inspect the SQL Django will run:

```bash
python manage.py sqlmigrate store 0001
```

---

## 8. The Django admin: your product manager

The admin is a complete CRUD (Create, Read, Update, Delete) interface generated
from your models. **This is where the shop owner adds products.** You do not
need to build a product form yourself.

### 8.1 Create the first admin user

```bash
python manage.py createsuperuser
```

Or, as in this project, let `seed_products` create `admin / Admin@123`.

### 8.2 Register models and customise the screens

Open `store/admin.py`:

```python
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "stock", "is_active", "created_at")
    list_filter = ("category", "is_active")
    list_editable = ("price", "stock", "is_active")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")
```

What each option does:

| Option | Effect |
|--------|--------|
| `list_display` | columns on the list page |
| `list_filter` | filter sidebar on the right |
| `list_editable` | edit price/stock directly in the list |
| `search_fields` | search box at the top |
| `prepopulated_fields` | slug fills in as you type the name |
| `readonly_fields` | shown but not editable |

### 8.3 Orders in the admin

```python
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = ("product", "product_name", "price", "quantity", "line_total")
```

An **inline** shows the order's items *inside* the order page. The owner opens
one order, sees the products, and changes `status` from *Placed* to *Packed* to
*Shipped* to *Delivered*.

### 8.4 Admin branding

```python
admin.site.site_header = "Verdia Store Administration"
admin.site.site_title = "Verdia Store"
admin.site.index_title = "Manage your store"
```

Small touch, but it makes the project feel finished.

**Try it:** log in at `/admin/`, add a product, then refresh the shop home page.

---

## 9. URLs: matching a web address to code

### 9.1 Root URLs

`config/urls.py`:

```python
urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("store.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

- `admin/` hands everything under `/admin/` to Django's admin.
- `""` hands everything else to the `store` app (shop, cart, checkout,
  accounts, orders, and the staff `/dashboard/`).
- The `static(...)` line lets the development server show uploaded images.
  In production a real web server does this instead.

### 9.2 App URLs

`store/urls.py`:

```python
urlpatterns = [
    path("", views.home, name="home"),

    path("shop/", views.product_list, name="product_list"),
    path("shop/category/<slug:category_slug>/", views.product_list,
         name="product_list_by_category"),
    path("product/<slug:slug>/", views.product_detail, name="product_detail"),

    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/update/<int:item_id>/", views.update_cart, name="update_cart"),
    path("cart/remove/<int:item_id>/", views.remove_from_cart, name="remove_from_cart"),

    path("checkout/", views.checkout, name="checkout"),
    path("order/success/<str:order_number>/", views.order_success,
         name="order_success"),
    path("orders/", views.order_history, name="order_history"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),

    path("register/", views.register, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    path("dashboard/", views.dashboard, name="dashboard"),
]
```

A path has three parts:

```python
path("product/<slug:slug>/", views.product_detail, name="product_detail")
#      ^ address pattern      ^ view function      ^ name used in templates
```

**Converters**:

| Converter | Matches | Example |
|-----------|---------|---------|
| `<int:pk>` | digits | `42` |
| `<slug:slug>` | letters, numbers, hyphens | `bluetooth-speaker` |
| `<str:order_number>` | any text without `/` | `ORD-1CB4FD24` |

**Why names matter:** in templates you write `{% url 'cart' %}` instead of
`/cart/`. If you later change the address, every link updates automatically.
This is one of Django's best features — use it everywhere.

---

## 10. Views: the code behind each page

A **view** is a Python function that receives a `request` and returns a
`response`. Open `store/views.py`.

### 10.1 A simple view

```python
def home(request):
    products = Product.objects.filter(is_active=True)[:8]
    categories = Category.objects.all()
    return render(request, "store/home.html", {
        "products": products,
        "categories": categories,
    })
```

Step by step:

1. `Product.objects` is the **ORM** (Object-Relational Mapper). It lets you use
   Python instead of SQL.
2. `.filter(is_active=True)` becomes `WHERE is_active = 1`.
3. `[:8]` becomes `LIMIT 8`.
4. `render()` combines the template with a **context** (a dictionary) and
   returns HTML.

### 10.2 The ORM in one minute

```python
Product.objects.all()                       # every product
Product.objects.filter(stock__gt=0)         # stock > 0
Product.objects.get(slug="yoga-mat")        # exactly one (error if 0 or 2+)
Product.objects.filter(name__icontains="mat")  # case-insensitive search
Product.objects.order_by("-price")          # highest first
Category.objects.get(pk=1).products.all()   # related objects
product.cart_items.count()                  # reverse relation
```

`__` (double underscore) means “look inside”: `stock__gt` = stock greater than,
`name__icontains` = name contains (case-insensitive), `created_at__year=2026`.

### 10.3 Product list with search, sort and pages

```python
def product_list(request, category_slug=None):
    products = Product.objects.filter(is_active=True).select_related("category")

    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    query = request.GET.get("q", "").strip()
    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
        )

    sort = request.GET.get("sort", "newest")
    sort_map = {
        "newest": "-created_at",
        "price_asc": "price",
        "price_desc": "-price",
        "name": "name",
    }
    products = products.order_by(sort_map.get(sort, "-created_at"))

    paginator = Paginator(products, 9)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "store/product_list.html", {
        "page_obj": page_obj,
        "category": category,
        "query": query,
        "sort": sort,
    })
```

Three things worth copying into every project:

- **`select_related("category")`** loads the category in the same query. Without
  it, showing 9 products runs 10 queries (the “N+1 problem”).
- **`Q(...) | Q(...)`** builds an `OR` search across several columns.
- **`Paginator`** splits results into pages. The template reads
  `page_obj.paginator.count`, `page_obj.has_next`, etc.

### 10.4 Detail view

```python
def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("category"),
        slug=slug,
        is_active=True,
    )
    related = (Product.objects.filter(category=product.category, is_active=True)
               .exclude(pk=product.pk)[:4])
    return render(request, "store/product_detail.html",
                  {"product": product, "related": related})
```

`get_object_or_404` returns a nice 404 page instead of crashing if the product
does not exist or is inactive.

### 10.5 Cart views

```python
@login_required
def cart_view(request):
    items, totals = cart_totals(request.user)
    return render(request, "store/cart.html", {"items": items, **totals})


@login_required
@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)

    if product.stock <= 0:
        messages.error(request, "Sorry, this product is out of stock.")
        return redirect(product.get_absolute_url())

    try:
        quantity = max(1, int(request.POST.get("quantity", 1)))
    except (TypeError, ValueError):
        quantity = 1

    item, created = CartItem.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={"quantity": min(quantity, product.stock)},
    )
    if not created:
        item.quantity = min(item.quantity + quantity, product.stock)
        item.save(update_fields=["quantity"])
        if item.quantity >= product.stock:
            messages.warning(request, f"Only {product.stock} left in stock.")

    messages.success(request, f"{product.name} added to your cart.")
    return redirect("cart")
```

Two decorators do a lot of work:

- **`@login_required`** — if not logged in, redirect to the login page *and*
  remember where the user was going (`?next=/cart/`).
- **`@require_POST`** — refuse GET requests. Changing data must be a POST, so a
  link or prefetch cannot accidentally add items to a cart.

`get_or_create` returns `(object, created)`. If the row exists it returns it
with `created=False`; otherwise it creates it with the `defaults`.

`update_fields=[...]` tells Django to update only that column. Small
optimisation, good habit.

### 10.6 Redirect after POST (PRG pattern)

Every view that changes data ends with `return redirect(...)`, never
`return render(...)`. This is the **Post/Redirect/Get** pattern:

1. Browser POSTs the form.
2. Server changes the database and redirects.
3. Browser GETs the new page.

Without it, refreshing the page would re-submit the form (and create a second
order!). This pattern is why the checkout redirects to the success page.

### 10.7 Staff-only dashboard

```python
@login_required
def dashboard(request):
    if not request.user.is_staff:
        raise PermissionDenied
    ...
```

`is_staff` is `True` for admin users. A normal customer who types `/dashboard/`
gets a **403 Forbidden** page. The test suite checks this.

The dashboard uses `aggregate`:

```python
revenue = (Order.objects.exclude(status="cancelled")
           .aggregate(total=Sum("total"))["total"] or Decimal("0.00"))
```

`.aggregate()` runs one SQL query and returns a dictionary, e.g.
`{"total": Decimal("1888.95")}`.

---

## 11. Templates: turning data into HTML

### 11.1 Template inheritance

`templates/base.html` holds everything every page shares: the `<head>`,
Bootstrap, the navbar, the messages, the footer.

```django
<main class="container py-4">
    {% for message in messages %}
        <div class="alert alert-{{ message.tags }} alert-dismissible fade show">
            {{ message }}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    {% endfor %}

    {% block content %}{% endblock %}
</main>
```

A page “extends” it and fills the block:

```django
{% extends "base.html" %}
{% block title %}Your cart — Verdia{% endblock %}
{% block content %}
    <h1>Your cart</h1>
    ...
{% endblock %}
```

This is why changing the navbar once updates every page.

### 11.2 The three template tags you need most

```django
{{ variable }}                 {# print a value #}
{% tag %}                      {# do something #}
{# comment #}
```

**`{% for %}` and `{% empty %}`:**

```django
{% for product in products %}
    <p>{{ product.name }}</p>
{% empty %}
    <p>No products yet.</p>
{% endfor %}
```

`{% empty %}` is the “else” of a loop — much cleaner than checking
`{% if products %}` first.

**`{% if %}`:**

```django
{% if product.compare_at_price %}
    <span class="text-decoration-line-through">₹{{ product.compare_at_price }}</span>
{% endif %}
```

**`{% url %}`:**

```django
<a href="{% url 'product_detail' product.slug %}">{{ product.name }}</a>
```

**`{% csrf_token %}`:** must be inside every `<form method="post">`. It protects
against Cross-Site Request Forgery. Django rejects POSTs without it.

### 11.3 Filters

Filters transform a value with `|`:

```django
{{ product.price|floatformat:2 }}     {# 1799.00 #}
{{ order.created_at|date:"d M Y" }}    {# 02 Dec 2026 #}
{{ description|linebreaks }}           {# paragraphs #}
{{ count|pluralize }}                  {# "" or "s" #}
```

### 11.4 Reusable snippets with `{% include %}`

`templates/store/_product_card.html` is one product card. Both the home page and
the product list use it:

```django
{% include "store/_product_card.html" %}
```

Because the loop variable is called `product` in both places, the include just
works. The leading underscore is a naming convention meaning “partial, not a
full page”.

### 11.5 Accessing related objects in templates

Django templates call methods without parentheses:

```django
{{ product.category.name }}       {# product.category.name #}
{{ item.product.get_image_url }}  {# product.get_image_url() #}
{{ order.items.all }}             {# order.items.all() #}
{% for item in order.items.all %} ... {% endfor %}
{% if item.product %} ... {% endif %}
```

Note `{% if item.product %}` in `order_detail.html`: `product` can be `None`
if the product was deleted, so the template must handle that.

---

## 12. Forms: safe input from users

HTML forms are where most security bugs live. Django forms handle validation,
type conversion and error messages for you. Open `store/forms.py`.

### 12.1 A plain form

```python
class CheckoutForm(forms.Form):
    full_name = forms.CharField(
        max_length=120,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control"}),
    )
    ...
```

- Each field is validated automatically: `EmailField` must look like an email,
  `max_length` is enforced.
- `widget=...` adds Bootstrap classes so the inputs look right without writing
  HTML by hand.

### 12.2 Using it in a view

```python
if request.method == "POST":
    form = CheckoutForm(request.POST)
    if form.is_valid():
        data = form.cleaned_data      # safe, converted Python values
        ...
else:
    form = CheckoutForm(initial={...})
```

- `request.POST` is raw user input. Never trust it.
- `form.is_valid()` checks everything at once.
- `form.cleaned_data` is the cleaned, typed result.
- On error, the same `form` is passed back to the template and the errors show
  under each field.

### 12.3 Register form

```python
class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email
```

`UserCreationForm` gives you password hashing and the password rules from
`settings.AUTH_PASSWORD_VALIDATORS` for free. `clean_email` is a **custom
validator** for one field: it must start with `clean_` and return the value.

### 12.4 Login with username *or* email

```python
class LoginForm(AuthenticationForm):
    def clean(self):
        identifier = self.cleaned_data.get("username")
        if identifier and "@" in identifier:
            user = User.objects.filter(email__iexact=identifier).first()
            if user:
                self.cleaned_data["username"] = user.username
        return super().clean()
```

If the user typed an email, swap it for the username before Django checks the
password. That is all it takes to support both.

---

## 13. Login and registration

Django ships with a full auth system: password hashing (PBKDF2 by default),
sessions, password reset, permissions, groups.

### 13.1 Register

```python
def register(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)             # log them in immediately
            messages.success(request, "Welcome! Your account is ready.")
            return redirect("home")
    else:
        form = RegisterForm()

    return render(request, "store/register.html", {"form": form})
```

### 13.2 Login

```python
def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, "Welcome back!")
            return redirect(request.GET.get("next") or "home")
    else:
        form = LoginForm(request)

    return render(request, "store/login.html", {"form": form})
```

`request.GET.get("next")` is how `@login_required` sends the user back to the
page they originally wanted (for example `/cart/`) after logging in.

### 13.3 Logout must be POST

```python
@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("home")
```

Logging out via a GET link is a security problem: an image on another site
could log your users out. The template uses a tiny form with a CSRF token.

### 13.4 Passwords

Passwords are **never** stored in plain text. In the database you will see
something like:

```
pbkdf2_sha256$870000$...$...
```

`set_password("Admin@123")` hashes it; `check_password("Admin@123")` compares.
You never write hashing code yourself. This is exactly why we use Django's
`User` model instead of inventing our own.

---

## 14. The cart and the maths of money

### 14.1 One source of truth for totals

```python
def cart_totals(user):
    items = CartItem.objects.filter(user=user).select_related("product")
    subtotal = sum((item.line_total for item in items), Decimal("0.00"))

    free_shipping_above = Decimal(settings.FREE_SHIPPING_ABOVE)
    shipping = (Decimal("0.00")
                if subtotal >= free_shipping_above
                else Decimal(settings.SHIPPING_FEE))
    tax = (subtotal * Decimal(str(settings.TAX_RATE))).quantize(Decimal("0.01"))
    total = subtotal + shipping + tax

    return items, {
        "subtotal": subtotal,
        "shipping": shipping,
        "tax": tax,
        "total": total,
    }
```

Why this helper matters:

- The cart page, checkout page and order creation all need the **same**
  numbers. If you calculate them in three places, they will eventually
  disagree. One function prevents that bug.
- `sum(..., Decimal("0.00"))` starts from a Decimal, not `0`, because
  `Decimal + int` can raise a `TypeError`.
- `.quantize(Decimal("0.01"))` rounds money to two decimal places.

### 14.2 Why `Decimal` and not `float`

```python
>>> 0.1 + 0.2
0.30000000000000004
>>> Decimal("0.1") + Decimal("0.2")
Decimal('0.3')
```

Floats are binary approximations. For money, use `Decimal` everywhere:
the model field, the calculations, and the templates (Django formats them).

### 14.3 Stock

Stock is checked in three places:

1. `add_to_cart` — cannot add more than available.
2. `update_cart` — quantity is capped at `product.stock`.
3. `checkout` — checks again right before creating the order (someone else may
   have bought the last item while this user was typing their address).

---

## 15. Checkout: the most important view

```python
@login_required
def checkout(request):
    items, totals = cart_totals(request.user)

    if not items:
        messages.info(request, "Your cart is empty. Add a product first.")
        return redirect("product_list")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            for item in items:
                if item.quantity > item.product.stock:
                    messages.error(request,
                        f"Not enough stock for {item.product.name}. "
                        "Please update your cart.")
                    return redirect("cart")

            with transaction.atomic():
                order = Order.objects.create(
                    user=request.user,
                    full_name=form.cleaned_data["full_name"],
                    ...
                    subtotal=totals["subtotal"],
                    shipping=totals["shipping"],
                    tax=totals["tax"],
                    total=totals["total"],
                )

                for item in items:
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        product_name=item.product.name,
                        price=item.product.price,
                        quantity=item.quantity,
                    )
                    item.product.stock -= item.quantity
                    item.product.save(update_fields=["stock"])

                items.delete()

            messages.success(request, "Order placed successfully!")
            return redirect("order_success", order_number=order.order_number)
    else:
        form = CheckoutForm(initial={
            "full_name": request.user.get_full_name() or request.user.username,
            "email": request.user.email,
        })

    return render(request, "store/checkout.html",
                  {"form": form, "items": items, **totals})
```

### Why `transaction.atomic()`?

An order is **several** database writes:

1. create `Order`
2. create each `OrderItem`
3. reduce each product's stock
4. delete the cart

If the server crashes between step 2 and step 3, you would have an order but
no stock reduction. `transaction.atomic()` wraps everything in one transaction:

- all writes succeed → commit
- any exception → **rollback everything**

This is a database concept, not a Django trick. Every real shop needs it.

### Why check stock again?

Between “add to cart” and “place order”, another customer may buy the last
item. The second check is the one that protects the inventory.

### Why delete the cart inside the transaction?

If order creation succeeds, the cart should be empty. If anything fails, the
cart must remain so the customer can retry.

### The order success URL

```python
return redirect("order_success", order_number=order.order_number)
```

`order_number` is generated in `Order.save()` as `ORD-` + 8 random hex
characters, e.g. `ORD-1CB4FD24`. The success view only shows the order to the
user who owns it:

```python
order = get_object_or_404(Order, order_number=order_number, user=request.user)
```

Without `user=request.user`, anyone could read anyone's order by guessing a
number.

---

## 16. The context processor: values on every page

Some values are needed in **every** template: the cart badge, the category
menu, the shipping rules in the footer.

```python
def store_extras(request):
    cart_count = 0
    if request.user.is_authenticated:
        cart_count = (CartItem.objects.filter(user=request.user)
                      .aggregate(total=Sum("quantity"))["total"] or 0)

    return {
        "cart_count": cart_count,
        "nav_categories": Category.objects.all(),
        "SHIPPING_FEE": settings.SHIPPING_FEE,
        "FREE_SHIPPING_ABOVE": settings.FREE_SHIPPING_ABOVE,
    }
```

A **context processor** is a function that adds keys to the context of every
template. It is registered in `settings.py` under `context_processors`.

Trade-off: it runs on every request, so keep it cheap. Two small queries here
are fine. If the site grew, you would cache the category list.

---

## 17. Static files and uploaded images

### 17.1 Static files

```
static/css/style.css      ->  /static/css/style.css
```

In a template:

```django
{% load static %}
<link rel="stylesheet" href="{% static 'css/style.css' %}">
```

Never hard-code `/static/...`. `{% static %}` respects `STATIC_URL` and later
lets you move to a CDN.

Bootstrap and Bootstrap Icons come from a CDN in `base.html`, so the page needs
internet for the full styling.

### 17.2 Uploaded images

```python
image = models.ImageField(upload_to="products/", blank=True)
```

- `upload_to="products/"` means files land in `media/products/`.
- `request.FILES` is handled by the form in the admin automatically.
- During development, `config/urls.py` serves `MEDIA_URL` via `static(...)`.
- In production, nginx/Apache (or S3) serves media; Django is not good at
  serving files.

`Product.get_image_url()` prefers the uploaded file, then the external URL, then
a placeholder. This is why `seed_products` can use Unsplash links without
downloading anything.

---

## 18. Tests: proof that it works

Open `store/tests.py`. Tests are normal Python that call your views with a fake
browser (`self.client`).

```python
class ShopFlowTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Electronics")
        self.product = Product.objects.create(
            category=self.category,
            name="Test Headphones",
            description="A product used by the tests.",
            price=Decimal("1000.00"),
            stock=10,
        )
        self.customer = User.objects.create_user(
            username="customer", email="customer@example.com",
            password="TestPass@123",
        )
```

`setUp` runs before every test, so each test starts from a clean, known state.
Django creates a **separate test database** (`test_verdia_db`) and destroys it
afterwards, so your real `verdia_db` is never touched.

### The full checkout test

```python
def test_full_checkout_flow(self):
    self.client.login(username="customer", password="TestPass@123")

    self.client.post(reverse("add_to_cart", args=[self.product.id]),
                     {"quantity": 2})
    self.assertEqual(CartItem.objects.get().quantity, 2)

    self.client.post(reverse("checkout"), {
        "full_name": "Test Customer",
        "email": "customer@example.com",
        "phone": "9999999999",
        "address": "1 Test Street",
        "city": "Pune",
        "state": "Maharashtra",
        "zip_code": "411001",
    })

    order = Order.objects.get()
    self.assertEqual(order.items.count(), 1)
    # Subtotal 2000 is above the free-shipping threshold, plus 5% tax.
    self.assertEqual(order.total, Decimal("2100.00"))
    self.assertEqual(CartItem.objects.count(), 0)

    self.product.refresh_from_db()
    self.assertEqual(self.product.stock, 8)
```

This one test proves the most valuable path in the whole app: cart → order →
totals → stock → cart cleared.

Run them:

```bash
python manage.py test
```

You should see `Ran 7 tests ... OK`.

> Write a test **before** you change a model or a price rule. When the test goes
> red, you know exactly what you broke.

---

## 19. Build order checklist

Do not build the whole site at once. Build it in this order and check the
browser after every step.

- [ ] **Step 1** — `startproject` + `startapp store`, add `"store"` to
      `INSTALLED_APPS`, run `migrate`, see the rocket page.
- [ ] **Step 2** — Write `Category` and `Product` in `store/models.py`.
      `makemigrations` + `migrate`.
- [ ] **Step 3** — Register both in `store/admin.py`. `createsuperuser`.
      Add one category and one product in `/admin/`.
- [ ] **Step 4** — Add `store/urls.py`, a `home` view and `home.html`. Show the
      product names. **Check the browser.**
- [ ] **Step 5** — Build `templates/base.html` with Bootstrap and a
      navbar. Make `store/home.html` extend it.
- [ ] **Step 6** — Product list, detail page, category filter, search.
- [ ] **Step 7** — Register/login/logout. Use `UserCreationForm`. Check that
      `/cart/` redirects to login when logged out.
- [ ] **Step 8** — `CartItem` model + add/update/remove views. Show the badge.
- [ ] **Step 9** — `cart_totals()` and the cart page. Verify the maths by hand.
- [ ] **Step 10** — `Order` + `OrderItem`, `CheckoutForm`, checkout view with
      `transaction.atomic()`.
- [ ] **Step 11** — Order success, history and detail pages.
- [ ] **Step 12** — Staff dashboard view in `store/views.py` with `Sum` and a
      low-stock list. Template `templates/store/dashboard.html`.
- [ ] **Step 13** — `seed_products` command so classmates can start quickly.
- [ ] **Step 14** — Tests for the full flow.
- [ ] **Step 15** — Polish: messages, empty states, mobile layout, 404s.

If you get stuck, compare your file with this project's file. The code here is
the reference, not a magic trick.

---

## 20. Common errors and what they mean

| Error | Usual cause | Fix |
|-------|-------------|-----|
| `ModuleNotFoundError: No module named 'django'` | venv not active | activate `.venv`, `pip install -r requirements.txt` |
| `relation "store_product" does not exist` | migrations not applied | `python manage.py migrate` |
| `TemplateDoesNotExist: store/home.html` | file in the wrong folder or `DIRS` wrong | put it in `templates/store/`, check `TEMPLATES["DIRS"]` |
| `NoReverseMatch: 'home'` | URL name missing/typo | check `name="home"` in `urls.py` |
| `Page not found (404)` | product inactive or slug wrong | check `is_active`, check the URL |
| `CSRF verification failed` | missing `{% csrf_token %}` | add it inside the `<form>` |
| `This field is required` | form field missing from POST | make sure the input has the right `name` |
| `IndentationError` | mixed tabs/spaces | use 4 spaces, format with an editor |
| `OperationalError: connection refused` | PostgreSQL is not running | `powershell -File scripts\start_postgres.ps1` |
| `password authentication failed for user "verdia_user"` | `.env` does not match the role | rerun `scripts\setup_postgres.ps1` or fix `.env` |
| Images 404 | forgot media URL line or no internet | check `config/urls.py`, check the URL |
| `DisallowedHost` | wrong host header | add the host to `ALLOWED_HOSTS` |
| `django-admin not recognized` | Scripts not on PATH | use `python -m django ...` |

**Debugging habit:** read the **last** line of the traceback first. It names the
file and line. Then read upwards until you find *your* code.

---

## 21. Exercises to level up

Do them in order. Each one teaches a real Django skill.

### Beginner

1. **Add a "New" badge** to products created in the last 7 days.
   *Hint:* `product.created_at` and `timezone.now()`.
2. **Show "Only X left"** when stock is 5 or less on the product card.
3. **Add a size/colour field** to `Product` with a `CharField` and `choices`.
4. **Sort by name descending** as a new option in the product list.
5. **Add a contact page** with a form that just prints to the console.

### Intermediate

6. **Wishlist** — a `WishlistItem` model, a heart button, and a `/wishlist/`
   page. Reuse the `CartItem` pattern.
7. **Coupon codes** — a `Coupon` model with `code`, `percent_off`, `active`.
   Apply it in `cart_totals()` and store the discount on the `Order`.
8. **Order cancellation** — a POST view that sets `status="cancelled"` and puts
   the stock back. Only the owner can cancel, and only while `placed`.
9. **Product reviews** — `Review` model with a 1–5 rating, average rating on the
   product page, one review per user per product.
10. **Email receipt** — use Django's `send_mail` with the console email backend
    in development.

### Advanced

11. **Stock-safe checkout under load** — use `select_for_update()` inside the
    transaction so two customers cannot buy the same last item.
12. **Custom user model** — start a new project with an `accounts` app and
    `AUTH_USER_MODEL = "accounts.User"`. (Do this at the *start* of a project,
    not halfway through.)
13. **REST API** — add Django REST Framework and expose products read-only.
14. **Payment** — integrate Razorpay/Stripe **test mode** and create the order
    only after the payment webhook succeeds.
15. **Deployment** — Postgres, `DEBUG=False`, `collectstatic`, Gunicorn, nginx.

---

## 22. Going to production

This project is configured for **learning**. Before real users:

1. **`DEBUG = False`** in `settings.py`.
2. **New `SECRET_KEY`**, loaded from an environment variable, never committed.
3. **`ALLOWED_HOSTS`** set to your real domain.
4. **A managed PostgreSQL service** with automated backups, not a laptop cluster.
5. **`collectstatic`** and let nginx/WhiteNoise serve static files.
6. **Serve media** from nginx or cloud storage (S3/Cloudinary).
7. **HTTPS** and `SECURE_*` settings (`SECURE_SSL_REDIRECT`,
   `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`).
8. **Backups** of the database and media folder, tested by restoring them.
9. **Real payments** — never store card numbers yourself; use a provider.
10. **Monitoring** — logs, error tracking (Sentry), uptime checks.

A useful production checklist lives at
<https://docs.djangoproject.com/en/stable/howto/deployment/checklist/>.

---

## Final words

You have now seen a complete, working shop:

- models that describe real data,
- views that implement real rules,
- templates that render real pages,
- forms that accept real input safely,
- an admin that lets a non-programmer run the shop,
- tests that prove it all works.

Every large ecommerce site is this, plus scale. Learn this flow until you can
rebuild it from an empty folder without looking. That is the goal of the
30 days.
