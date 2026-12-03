# 30-Day Plan — Build Verdia (Single-Vendor Ecommerce)

A day-by-day classroom plan for interns who know basic Python, HTML and CSS.
By **Day 30** every student has their own working shop with an admin who adds
products, a customer cart, and a checkout that creates real orders.

**Reference code:** this `verdia-single-vendor` folder.
**Explanations:** `GUIDE.md`.
**Setup:** `README.md`.

---

## How to use this plan

### Daily rhythm (about 4 hours)

| Time | Activity |
|------|----------|
| 0:00 – 0:20 | Instructor demos **today's goal** on the projector |
| 0:20 – 0:40 | Students read the matching `GUIDE.md` section |
| 0:40 – 3:00 | Students build, instructor walks around |
| 3:00 – 3:40 | Pair review: swap screens, find one bug in each other's code |
| 3:40 – 4:00 | Commit/push, write 3 lines in the learning log |

### Ground rules for the class

1. **Type the code, don't paste it.** Muscle memory matters.
2. **Run the server after every change.** A page you can see is worth ten
   pages you imagine.
3. **Read the last line of the traceback first.**
4. **Commit every day**, even if it is broken. Use a message like
   `Day 12: cart update view`.
5. **Ask after 15 minutes stuck**, not after 2 hours.
6. **Never edit `ECOMMERCE/`** (the multi-vendor project). This plan uses only
   `verdia-single-vendor/`.

### What "done" means each day

A day is done when the **"Done when"** column is true **and** the student has
pushed a commit. Screenshots in the learning log are encouraged.

---

## Week 1 — Foundations and the product catalog

**Theme:** understand Django's request/response cycle, build models, use the
admin, render the first pages.

| Day | Topic | Build | Done when |
|-----|-------|-------|-----------|
| **1** | What is a web app? What is Django? | Install Python, create `.venv`, `pip install django Pillow`, `startproject config .`, `startapp store` | `python manage.py runserver` shows the rocket page at `127.0.0.1:8000` |
| **2** | Project vs app, settings, URLs | Read `settings.py`. Add `"store"` to `INSTALLED_APPS`. Create `store/urls.py` with a `home` view returning `HttpResponse("hello")`. Wire `config/urls.py`. | `/` shows your text; `/admin/` shows the admin login |
| **3** | Models 101 | Write `Category` and `Product` (no relations yet). Add `__str__`. `makemigrations` + `migrate`. | `python manage.py shell` can create and print a product |
| **4** | Relationships and money | Add `ForeignKey` category, `DecimalField` price, `compare_at_price`, `stock`, `is_active`. Add `get_absolute_url`, slug auto-generation. Migrate. | Two products in two categories exist in the DB |
| **5** | The Django admin | Register `Category` and `Product` in `admin.py` with `list_display`, `list_filter`, `search_fields`, `prepopulated_fields`. `createsuperuser`. | Admin can add a product and it appears in the admin list |
| **6** | Templates and inheritance | Create `templates/base.html` with Bootstrap CDN and a navbar. Create `templates/store/home.html` that `{% extends %}` it. Pass products from the view. | Home page shows product names and prices, styled by Bootstrap |
| **7** | Review + first milestone | Fix bugs, add empty states ("No products yet"), write learning log. **Milestone 1 demo:** admin adds a product → it appears on the home page. | Every student demos the milestone; instructor signs off |

**Week 1 deliverable:** a styled home page fed by the database, with products
created through the admin.

---

## Week 2 — Storefront and accounts

**Theme:** build the browsing experience and a real login system.

| Day | Topic | Build | Done when |
|-----|-------|-------|-----------|
| **8** | Product list and cards | `product_list` view, `Paginator`, `_product_card.html` partial, `{% include %}` | `/shop/` shows a grid of cards with prices |
| **9** | Search, sort, categories | `Q()` search, `sort` query param, category filter view + URL | Searching "mat" finds the Yoga Mat; sorting by price works |
| **10** | Product detail | `product_detail` view with `get_object_or_404`, breadcrumbs, related products | Clicking a card opens the detail page; unknown slug gives a 404 |
| **11** | Static files and images | `static/css/style.css`, `{% static %}`, `MEDIA_URL`/`MEDIA_ROOT`, `ImageField`, `get_image_url()` | Product photos display (uploaded or URL) |
| **12** | Registration | `RegisterForm(UserCreationForm)`, `register` view, `register.html`, auto-login after signup | A new user can register and lands on the home page |
| **13** | Login / logout | `LoginForm` with email support, `login_view`, POST-only `logout_view`, navbar user menu, `@login_required` | Logged-out `/cart/` redirects to `/login/?next=/cart/`; after login it returns to `/cart/` |
| **14** | Review + milestone 2 | Polish forms and error messages. **Milestone 2 demo:** browse → search → open product → register → login → logout. | Every student demos; no 500 errors in the flow |

**Week 2 deliverable:** a browsable catalog and working accounts.

---

## Week 3 — Cart, totals and checkout

**Theme:** the heart of ecommerce — moving money and stock correctly.

| Day | Topic | Build | Done when |
|-----|-------|-------|-----------|
| **15** | Cart model | `CartItem` with a unique constraint on `(user, product)`, `line_total` property. Migrate. | Shell can add two items for one user; adding the same product twice is blocked by the constraint |
| **16** | Add to cart | `add_to_cart` with `@login_required`, `@require_POST`, stock check, `get_or_create`, messages | Clicking "Add to cart" shows a green message and a badge count |
| **17** | Cart page | `cart_view`, `cart.html` table, update-quantity form, remove form, empty state | Quantity changes persist after refresh; remove works |
| **18** | Money maths | `cart_totals()` helper: subtotal, flat ₹49 shipping, free above ₹999, 5% tax. Show on cart page. | Totals match a hand calculation for 3 different carts |
| **19** | Checkout form | `CheckoutForm`, `checkout.html` two-column layout, prefill name/email | The form shows validation errors for an invalid email |
| **20** | Creating the order | `Order` + `OrderItem` models. `transaction.atomic()`, copy address, snapshot price, reduce stock, clear cart. Migrate. | One checkout creates one order, N order items, stock drops, cart becomes empty |
| **21** | Review + milestone 3 | Test edge cases: empty cart, out-of-stock, quantity > stock. **Milestone 3 demo:** full purchase from home page to "thank you". | Every student completes a purchase twice in a row without errors |

**Week 3 deliverable:** a working cart and a checkout that reliably creates
orders and updates stock.

---

## Week 4 — Orders, admin tools, quality and launch

**Theme:** make it usable by a real shop owner, then make it trustworthy.

| Day | Topic | Build | Done when |
|-----|-------|-------|-----------|
| **22** | Order success page | `order_success` view scoped to `user=request.user`, `order_success.html` with order number and total | After checkout the URL contains the order number; another user gets a 404 |
| **23** | Order history and detail | `order_history` with `prefetch_related`, `order_detail` with items, address, payment summary | "My orders" lists past orders; detail shows the snapshot price |
| **24** | Admin order management | `OrderItemInline`, `list_editable` status, search, readonly totals. Change an order to *Shipped*. | Admin can change status; the customer sees the new status |
| **25** | Staff dashboard | `dashboard` view with `is_staff` check, `Sum` revenue, counts, low-stock list | Customer gets 403; admin sees correct counts and revenue |
| **26** | Seed command | `seed_products` management command: categories, 10 products, admin + demo users, idempotent | A fresh classmate runs `migrate` + `seed_products` and gets a full shop |
| **27** | Tests | Write/execute the 7 tests: home, search, detail, register/login, login-required cart, full checkout, staff-only dashboard | `python manage.py test` prints `OK` |
| **28** | Polish and accessibility | Empty states, mobile layout, page titles, alt text, keyboard focus, 404 page, `python manage.py check --deploy` | Site works at 375 px width; no console errors |
| **29** | Documentation and dry run | Write `README.md` for your own project: setup, demo accounts, commands. Reset the database (`scripts\setup_postgres.ps1`, `flush`, `seed_products`) and rebuild from scratch following only your README. | A neighbour can set up your project using only your README |
| **30** | Final demo and review | Present: admin adds a product, customer buys it, admin ships it. Show one bug you fixed and one thing you would build next. | Instructor completes the rubric; project pushed to GitHub |

**Week 4 deliverable:** a documented, tested, presentable shop.

---

## Milestones and grading

| Milestone | Day | Weight | What is checked |
|-----------|-----|--------|-----------------|
| M1 — Catalog from admin | 7 | 15% | Admin adds product → visible on home |
| M2 — Accounts | 14 | 15% | Register, login, logout, protected pages |
| M3 — Purchase | 21 | 25% | Cart → checkout → order → stock reduced |
| M4 — Owner tools | 25 | 15% | Admin order status, staff dashboard |
| M5 — Quality | 29 | 15% | Tests pass, README works from scratch |
| Final demo | 30 | 15% | Clear explanation + working flow |

### Rubric for the final demo (100 points)

| Criteria | Points |
|----------|--------|
| Admin adds a product with an image and it appears on the shop | 15 |
| Customer registers and logs in | 10 |
| Search / category / sort work | 10 |
| Cart add, update, remove, correct totals | 15 |
| Checkout creates an order and reduces stock | 20 |
| Order history and detail are correct and private | 10 |
| Admin changes order status; dashboard shows stats | 10 |
| Tests pass; README rebuilds the project | 10 |

**Pass mark:** 60. **Distinction:** 85+ with at least one exercise from
`GUIDE.md` section 21 completed.

---

## Weekly homework (optional but recommended)

### Week 1
- Add a `brand` field to `Product` and show it on the card.
- Add 3 categories and 6 products of your own (not the seed data).

### Week 2
- Add a "New arrivals" section showing the 4 newest products.
- Make the navbar collapse correctly on a phone.
- Add a 404 page that links back to the shop.

### Week 3
- Add a "You may also like" section on the product page (same category).
- Show "Only X left" when stock ≤ 5.
- Write a test that checks shipping is ₹49 below ₹999 and free above it.

### Week 4
- Pick one **Intermediate** exercise from `GUIDE.md` section 21:
  wishlist, coupons, cancellation, reviews, or email receipts.
- Add it to your final demo and explain the design choices.

---

## Instructor notes

### Before Day 1
- Test the setup on the same OS the students use (Windows lab machines differ
  from macOS).
- Pre-install Python if lab machines block installers; otherwise keep the
  `python -m venv` step as a lesson.
- Have a known-good copy of `verdia-single-vendor` on a USB drive or private
  repo as a fallback.
- Check internet access: Bootstrap and the demo images come from CDNs.

### Common class-wide blockers

| Blocker | Prepare |
|---------|---------|
| PowerShell blocks venv activation | Teach `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `django-admin` not on PATH | Use `python -m django` in all instructions |
| Port 8000 in use | Teach `runserver 8001` |
| Students delete migrations | Keep a `migrations-backup/` copy for Day 7 |
| PostgreSQL connection refused | Run `scripts\start_postgres.ps1` before `runserver`; one cluster per student |
| Students compare with the reference and copy | Ask them to close the reference during build time; use it only when stuck |

### What to emphasise every week

- **Week 1:** the four-step cycle (URL → view → model → template). Say it daily.
- **Week 2:** names in `{% url %}` and `@login_required`.
- **Week 3:** `Decimal` for money, `transaction.atomic()` for multi-step writes,
  and the Post/Redirect/Get pattern.
- **Week 4:** tests are not extra work; they are how you change code without
  fear.

### If the class is ahead of schedule
- Add the wishlist (Day 20).
- Add coupon codes (Day 23).
- Deploy to PythonAnywhere or Render on Day 28 and use a real URL in the demo.

### If the class is behind
- Cut the staff dashboard (Day 25) to a demo only.
- Provide `seed_products` and the templates as starter files.
- Keep the purchase flow (Days 15–21) — it is the core of the course.

---

## The one-sentence summary

> A shop is: **products in a database**, **pages that show them**, **a cart that
> adds up money correctly**, **a checkout that writes an order in one
> transaction**, and **an admin that lets the owner run it without code**.

If a student can explain that sentence and point to the file that does each
part, they have passed.
