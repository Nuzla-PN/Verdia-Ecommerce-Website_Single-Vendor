# Verdia — Single-Vendor Ecommerce (Django Teaching Project)

A small, complete online shop built with **Django**, **PostgreSQL**, **server-rendered
templates** and **Bootstrap 5**.

There is **one shop owner (the admin)** who adds products. Customers register,
add products to a cart, and place an order. No React, no APIs, no payment
gateway — just the parts of Django every beginner needs to understand.

> This folder is a **separate project** from the multi-vendor `ECOMMERCE` project.
> Nothing here touches that project.

---

## What you get

| Area | What is included |
|------|------------------|
| Storefront | Home page, category pages, product list with search/sort/pagination, product detail |
| Cart | Add, update quantity, remove, live totals (subtotal + shipping + tax) |
| Checkout | Shipping form, stock check, order creation in a database transaction |
| Orders | Order success page, order history, order detail |
| Accounts | Register, login (username **or** email), logout |
| Admin | Django admin to add/edit products + a simple staff dashboard with sales stats |
| Data | `seed_products` creates categories, 10 products and (in local DEBUG mode) demo users |
| Tests | 7 tests covering the main customer flow |

**Shop rules (change them in `config/settings.py`):**

- Flat shipping: **₹49**
- Free shipping above: **₹999**
- Tax: **5%**

---

## Database (PostgreSQL)

Verdia uses **PostgreSQL**. The project ships with scripts that
create a private local cluster in `.pgdata/` on port **5433**, so it does not
touch any other PostgreSQL server on your machine.

**Requirements:** PostgreSQL 16 or newer installed. The scripts look for it in
`C:\Program Files\PostgreSQL\<version>\bin`.

```powershell
# First time only: create the cluster, role and database, and write .env
powershell -ExecutionPolicy Bypass -File scripts\setup_postgres.ps1

# Every later session: start the database before Django
powershell -ExecutionPolicy Bypass -File scripts\start_postgres.ps1

# Stop it when you are finished
powershell -ExecutionPolicy Bypass -File scripts\stop_postgres.ps1
```

Connection settings live in `.env` (git-ignored). Copy `.env.example` to `.env`
and change the values if you use an existing PostgreSQL server instead.

```
DB_NAME=verdia_db
DB_USER=verdia_user
DB_PASSWORD=change-me
DB_HOST=127.0.0.1
DB_PORT=5433
```

`setup_postgres.ps1` writes a local-only demo password to `.env`. Change it for
any shared or public database.

---

## Quick start (Windows / macOS / Linux)

```bash
# 1. Go into the project folder
cd "verdia-single-vendor"

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start PostgreSQL (Windows helper script)
powershell -ExecutionPolicy Bypass -File scripts\start_postgres.ps1
# First time on a new machine: run scripts\setup_postgres.ps1 instead.

# 5. Create the database tables
python manage.py migrate

# 6. Load demo categories, products and users
python manage.py seed_products

# 7. Run the site
python manage.py runserver
```

Open **http://127.0.0.1:8000/**

---

## Demo accounts

`seed_products` creates these accounts:

| Role | Username | Password | Where to log in |
|------|----------|----------|-----------------|
| Shop owner / admin | `admin` | `Admin@123` | `/admin/` (and `/dashboard/`) |
| Customer | `demo` | `Demo@12345` | `/login/` |

> **Local development only.** These accounts are created only when
> `DEBUG=True`. The production build sets `DEBUG=False` and
> `SEED_DEMO_USERS=0`, so they are **not** created on the public Render site.
> There, the admin comes from `DJANGO_SUPERUSER_*` environment variables.
>
> Never run `seed_products` on a public server with demo users enabled, and
> change these passwords before showing a local copy to anyone else.

---

## Public repository safety

These are git-ignored and must never be committed:

- `.env` — real database credentials
- `.pgdata/` — the local PostgreSQL data directory
- `pg.log`, `.venv/`, `staticfiles/`
- generated deck exports (`Verdia_Django_Course.pdf` / `.pptx`)

Production uses environment variables for `SECRET_KEY`, `DATABASE_URL`, and the
admin password. Keep it that way; do not hard-code real secrets in the repo.

---

## How the admin adds products

1. Log in at **http://127.0.0.1:8000/admin/** as `admin`.
2. Open **Store → Products → Add product**.
3. Fill in category, name, description, price, stock.
4. Add a photo by **uploading an image** *or* pasting an **image URL**.
5. Tick **Is active** and save.
6. The product appears on the shop immediately.

You can also use the friendly staff dashboard at **http://127.0.0.1:8000/dashboard/**
(visible in the user menu when a staff user is logged in).

---

## Project structure

```
verdia-single-vendor/
├── manage.py                  # Django command-line entry point
├── requirements.txt
├── .env                       # database credentials (git-ignored)
├── .env.example               # template for .env
├── .pgdata/                   # local PostgreSQL cluster (git-ignored)
├── scripts/                   # setup/start/stop PostgreSQL helpers
├── config/                    # the PROJECT (settings, root URLs)
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── store/                     # the APP (all shop logic)
│   ├── models.py              # Category, Product, CartItem, Order, OrderItem
│   ├── views.py               # pages + cart + checkout + auth + dashboard
│   ├── urls.py                # URL patterns for the app
│   ├── forms.py               # RegisterForm, LoginForm, CheckoutForm
│   ├── admin.py               # how the admin screens look
│   ├── context_processors.py  # cart badge + categories on every page
│   ├── tests.py               # 7 tests
│   ├── migrations/            # database change history
│   └── management/commands/seed_products.py
├── templates/
│   ├── base.html              # navbar, messages, footer
│   └── store/                 # one template per page
└── static/css/style.css       # small custom styles on top of Bootstrap
```

> Note: Django's built-in admin (the pages where products are added) ships
> with Django itself. `store/admin.py` is the configuration that decides
> which models appear there and how.

---

## Useful commands

```bash
python manage.py runserver              # start the dev server
python manage.py makemigrations         # create migration after changing models
python manage.py migrate                # apply migrations to the database
python manage.py createsuperuser        # create another admin user
python manage.py seed_products          # load demo data (safe to run again)
python manage.py test                   # run all tests
python manage.py shell                  # interactive Python with Django loaded
python manage.py check                  # look for configuration problems
```

---

## Common first-run problems

| Problem | Fix |
|---------|-----|
| `python` is not recognised | Install Python 3.10+ and tick **Add Python to PATH** |
| `No module named django` | Activate the virtual environment, then `pip install -r requirements.txt` |
| Images do not load | The demo products use Unsplash URLs, so you need internet. Uploaded images also work offline. |
| `no such table: store_product` / `relation "store_product" does not exist` | You forgot `python manage.py migrate` |
| `connection refused` on port 5433 | PostgreSQL is not running; run `scripts\start_postgres.ps1` |
| `password authentication failed for user "verdia_user"` | `.env` does not match the database role; rerun `scripts\setup_postgres.ps1` |
| Port 8000 already in use | `python manage.py runserver 8001` |
| `CSRF verification failed` | Do not remove `{% csrf_token %}` from forms |

---

## Where to go next

Read **`GUIDE.md`** for a from-scratch explanation of every file and how to
rebuild the project yourself, and **`30-DAY-PLAN.md`** for a day-by-day class
schedule with exercises and milestones.
