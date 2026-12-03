"""Modules 4-7: models/admin, URLs/views, templates, accounts."""
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from theme import (
    AMBER, AMBER_BG, BLUE, BLUE_BG, GREEN, GREEN_BG, INK, LINE, MUTED, PAPER,
    RED, RED_BG, SAGE, SAND, WHITE, arrow, bullets, bullets_slide, callout,
    card, cards_slide, code_box, code_slide, flow, footer, full_code_slide,
    header, new, notes, rect, screenshot_slide, section, slide_bg, stat_row,
    table_slide, text, two_col_cards,
)


# ---------------------------------------------------------------------------
# Module 4 - Models, migrations, admin
# ---------------------------------------------------------------------------
def module_4(prs):
    section(prs, "04", "Models, migrations, admin",
            "Design the database in Python, turn it into tables, and give the "
            "shop owner a real product manager for free.", "Days 4-6", "04")

    bullets_slide(
        prs, "04", "A model is a table with rules",
        [
            "One Python class = one database table.",
            "One attribute = one column with a type.",
            "Django's ORM writes the SQL for you.",
            "A ForeignKey creates a relationship, not a copy.",
            "Methods on the model add reusable behaviour.",
            "`makemigrations` writes the change, `migrate` applies it.",
            ("The database is PostgreSQL now, but the models never change.", 1),
        ],
        subtitle="You describe what the data looks like; Django handles how it is stored.",
        note="Use the spreadsheet analogy: a model is a sheet, a field is a "
             "column, a row is an object. The ORM is a translator: Python in, "
             "SQL out. Ask: if we move the database to another server, do we rewrite "
             "models.py? No - the ORM hides the difference.",
    )

    # ER diagram
    s = new(prs)
    y = header(s, "04", "Five tables, six relationships",
               "Category → Product → CartItem / OrderItem. User → CartItem / Order.")
    boxes = {
        "Category": (0.75, 1.65, 2.45, 1.30,
                     ["name", "slug", "created_at"]),
        "Product": (3.85, 1.45, 2.70, 2.05,
                    ["name, slug, price", "stock, image_url", "category FK"]),
        "CartItem": (8.75, 1.10, 2.55, 1.55,
                     ["user FK", "product FK", "quantity"]),
        "User": (0.75, 4.15, 2.45, 1.55,
                 ["Django built-in", "username, email", "password hash"]),
        "Order": (8.75, 3.55, 2.55, 1.75,
                  ["order_number", "address + money", "status"]),
        "OrderItem": (3.85, 4.55, 2.70, 1.55,
                      ["order FK", "product FK", "name + price copy"]),
    }
    for name, (x, by, w, h, fields) in boxes.items():
        rect(s, x, by, w, h, fill=WHITE, line=LINE, radius=0.08)
        rect(s, x, by, w, 0.36, fill=INK, line=None, radius=0.08)
        text(s, x + 0.16, by + 0.08, w - 0.32, 0.24, name, size=11.5,
             color=PAPER, bold=True)
        text(s, x + 0.16, by + 0.46, w - 0.32, h - 0.52,
             "\n".join(fields), size=8.8, color=MUTED, spacing=1.15)
    arrow(s, 3.20, 2.30, 3.85, 2.30)
    arrow(s, 6.55, 2.35, 8.75, 2.05)
    arrow(s, 3.20, 4.60, 8.75, 2.55)
    arrow(s, 3.20, 4.75, 8.75, 4.40)
    arrow(s, 8.75, 4.45, 6.55, 5.10)
    arrow(s, 6.55, 5.20, 8.80, 5.10)
    text(s, 3.28, 2.02, 0.6, 0.22, "1:N", size=8, color=MUTED, bold=True)
    text(s, 7.05, 1.95, 0.6, 0.22, "1:N", size=8, color=MUTED, bold=True)
    text(s, 5.20, 2.95, 1.2, 0.22, "user cart", size=8, color=MUTED, italic=True)
    footer(s, "04", len(prs.slides))
    notes(s, "Do not memorise the diagram; understand the direction. One "
             "category has many products. One user has many cart items, but only "
             "one row per product. One order has many order items. Ask: why is "
             "there no price column on CartItem? Because the price lives on "
             "Product; the cart line total is computed.")

    code_slide(
        prs, "04", "Category - the simplest model",
        "store/models.py",
        "class Category(models.Model):\n"
        "    name = models.CharField(max_length=100, unique=True)\n"
        "    slug = models.SlugField(max_length=120, unique=True,\n"
        "                            blank=True)\n"
        "    created_at = models.DateTimeField(auto_now_add=True)\n\n"
        "    class Meta:\n"
        "        ordering = [\"name\"]\n"
        "        verbose_name_plural = \"Categories\"\n\n"
        "    def save(self, *args, **kwargs):\n"
        "        if not self.slug:\n"
        "            self.slug = slugify(self.name)\n"
        "        super().save(*args, **kwargs)\n\n"
        "    def __str__(self):\n"
        "        return self.name",
        [
            "`unique=True` stops duplicate category names.",
            "`slug` is the URL-friendly version: Home & Living → home-living.",
            "`auto_now_add` stamps the row once, on creation.",
            "`__str__` controls how the object appears in admin.",
        ],
        why="A category is just a name and a URL key. Keeping it small makes the "
            "relationship with Product easy to reason about.",
        mistake="Using `auto_now_add=True` on a field you want to edit later. "
                "`auto_now` updates on every save; `auto_now_add` only once.",
        note="Show the admin list after creating two categories. The slug is "
             "filled by save(). Ask: what happens if you rename a category? The "
             "slug stays the same, so old links keep working. That is usually "
             "what you want.",
    )

    code_slide(
        prs, "04", "Category - URL and display helpers",
        "store/models.py",
        "    def get_absolute_url(self):\n"
        "        return reverse(\n"
        "            \"product_list_by_category\",\n"
        "            args=[self.slug],\n"
        "        )",
        [
            "One method gives every category its own link.",
            "`reverse()` builds the URL from the route's name.",
            "`args=[slug]` fills the `<slug:category_slug>` part.",
            "Templates call it as `{{ category.get_absolute_url }}`.",
        ],
        why="Never hard-code `/shop/category/electronics/`. If the route "
            "changes, every category link updates automatically.",
        mistake="Passing the whole object instead of the slug. `args` must match "
                "the URL pattern's converters.",
        note="Trace the reverse: the name `product_list_by_category` exists in "
             "store/urls.py. Ask: what would `reverse` return for a category "
             "called Home & Living? /shop/category/home-living/. Then click it "
             "in the navbar.",
    )

    code_slide(
        prs, "04", "Product - the fields that matter",
        "store/models.py",
        "class Product(models.Model):\n"
        "    category = models.ForeignKey(\n"
        "        Category, related_name=\"products\",\n"
        "        on_delete=models.PROTECT)\n"
        "    name = models.CharField(max_length=200)\n"
        "    slug = models.SlugField(max_length=220, unique=True,\n"
        "                            blank=True)\n"
        "    description = models.TextField()\n"
        "    price = models.DecimalField(\n"
        "        max_digits=10, decimal_places=2,\n"
        "        validators=[MinValueValidator(Decimal(\"0.01\"))])\n"
        "    compare_at_price = models.DecimalField(\n"
        "        max_digits=10, decimal_places=2,\n"
        "        null=True, blank=True)\n"
        "    stock = models.PositiveIntegerField(default=0)\n"
        "    image = models.ImageField(upload_to=\"products/\", blank=True)\n"
        "    image_url = models.URLField(blank=True)\n"
        "    is_active = models.BooleanField(default=True)",
        [
            "`PROTECT` stops deleting a category that still has products.",
            "`related_name` gives `category.products.all()`.",
            "`DecimalField` is mandatory for money.",
            "`is_active` hides a product without deleting its history.",
        ],
        why="The product table is the heart of the shop. Every page and every "
            "order reads from it.",
        mistake="Using FloatField for price. 0.1 + 0.2 becomes 0.30000000000004 "
                "and totals stop matching.",
        note="Explain PROTECT with a real scenario: try deleting Electronics in "
             "admin while it has products. Django refuses. That is safer than "
             "CASCADE, which would silently delete products. Ask: what does "
             "is_active give us? Soft hide - the product still exists for old "
             "orders.",
    )

    code_slide(
        prs, "04", "Product - automatic slugs",
        "store/models.py",
        "    def save(self, *args, **kwargs):\n"
        "        if not self.slug:\n"
        "            base = slugify(self.name) or \"product\"\n"
        "            slug = base\n"
        "            counter = 2\n"
        "            while Product.objects.filter(\n"
        "                    slug=slug).exclude(pk=self.pk).exists():\n"
        "                slug = f\"{base}-{counter}\"\n"
        "                counter += 1\n"
        "            self.slug = slug\n"
        "        super().save(*args, **kwargs)",
        [
            "Two products can share a name, but not a URL.",
            "The loop appends -2, -3, ... until the slug is free.",
            "`exclude(pk=self.pk)` lets an edit keep its own slug.",
            "`super().save()` is required - it writes the row.",
        ],
        why="Slugs are the public URL. They must be unique or two products "
            "would fight for the same page.",
        mistake="Forgetting `super().save()`. The slug is set in memory but the "
                "row is never written.",
        note="Create two products called Coffee Mug and show the second slug "
             "becomes coffee-mug-2. Ask: what happens when you edit the first "
             "one? The exclude keeps its original slug. This is a small piece of "
             "code that prevents a very confusing 500 error.",
    )

    code_slide(
        prs, "04", "Product - display properties",
        "store/models.py",
        "    @property\n"
        "    def in_stock(self):\n"
        "        return self.stock > 0\n\n"
        "    @property\n"
        "    def discount_percent(self):\n"
        "        if self.compare_at_price and \\\n"
        "                self.compare_at_price > self.price:\n"
        "            return round(\n"
        "                (self.compare_at_price - self.price)\n"
        "                / self.compare_at_price * 100)\n"
        "        return 0\n\n"
        "    def get_image_url(self):\n"
        "        if self.image:\n"
        "            return self.image.url\n"
        "        if self.image_url:\n"
        "            return self.image_url\n"
        "        return \"https://placehold.co/600x600?text=Verdia\"",
        [
            "`@property` looks like a field in templates.",
            "`in_stock` drives the Add to cart / Out of stock button.",
            "`discount_percent` feeds the green “% off” badge.",
            "`get_image_url` prefers upload, then URL, then placeholder.",
        ],
        why="Templates should not contain business logic. A property keeps the "
            "calculation in one place and readable.",
        mistake="Putting `{% if product.stock > 0 %}` in five templates instead "
                "of `product.in_stock`. One rule, one place.",
        note="Show the product card: it calls product.in_stock, "
             "product.discount_percent and product.get_image_url. Ask: which "
             "one caused the placeholder image when a product has no photo? "
             "get_image_url. This is how a model protects the presentation.",
    )

    code_slide(
        prs, "04", "Why money uses DecimalField",
        "store/models.py",
        "price = models.DecimalField(\n"
        "    max_digits=10,      # 8 digits before the decimal\n"
        "    decimal_places=2,   # exactly 2 after it\n"
        "    validators=[MinValueValidator(Decimal(\"0.01\"))],\n"
        ")\n\n"
        "# In the view, keep the same type:\n"
        "subtotal = sum((item.line_total for item in items),\n"
        "               Decimal(\"0.00\"))\n"
        "tax = (subtotal * Decimal(str(settings.TAX_RATE)))\\\n"
        "      .quantize(Decimal(\"0.01\"))",
        [
            "Floats store approximations; decimals store exact values.",
            "The validator blocks zero and negative prices.",
            "Start sums at Decimal(\"0.00\"), not 0.",
            "`quantize` rounds tax to paise, like a real invoice.",
        ],
        why="A shop must add money exactly. ₹0.01 errors look like bugs to "
            "customers and break reconciliation.",
        mistake="Mixing float and Decimal: `subtotal * 0.05` raises TypeError. "
                "Wrap the rate: `Decimal(str(TAX_RATE))`.",
        note="Show the Python float trap live: 0.1 + 0.2. Then show Decimal. "
             "Explain max_digits=10, decimal_places=2 means up to 99,999,999.99. "
             "Ask: why quantize? Because 5% of ₹999 is 49.95, but some rates "
             "produce long decimals that must round to paise.",
    )

    code_slide(
        prs, "04", "CartItem - one row per user per product",
        "store/models.py",
        "class CartItem(models.Model):\n"
        "    user = models.ForeignKey(\n"
        "        settings.AUTH_USER_MODEL, related_name=\"cart_items\",\n"
        "        on_delete=models.CASCADE)\n"
        "    product = models.ForeignKey(\n"
        "        Product, related_name=\"cart_items\",\n"
        "        on_delete=models.CASCADE)\n"
        "    quantity = models.PositiveIntegerField(default=1)\n"
        "    added_at = models.DateTimeField(auto_now_add=True)\n\n"
        "    class Meta:\n"
        "        ordering = [\"-added_at\"]\n"
        "        constraints = [\n"
        "            models.UniqueConstraint(\n"
        "                fields=[\"user\", \"product\"],\n"
        "                name=\"unique_cart_item_per_user\")\n"
        "        ]\n\n"
        "    @property\n"
        "    def line_total(self):\n"
        "        return self.product.price * self.quantity",
        [
            "The unique constraint prevents duplicate lines.",
            "Adding the same product increments quantity instead.",
            "CASCADE: delete a user, their cart disappears.",
            "`line_total` keeps price × quantity in one place.",
        ],
        why="The database enforces the rule, not just the view. Even if two "
            "requests arrive together, duplicates are impossible.",
        mistake="Allowing two rows for the same product and then showing the "
                "product twice in the cart with split quantities.",
        note="This is the first constraint in the project. Explain that a "
             "constraint is a promise the database keeps even if your Python "
             "has a bug. Ask: what happens if the view uses get_or_create and "
             "the constraint exists? It is safe - the second call finds the row.",
    )

    code_slide(
        prs, "04", "Order - the address snapshot",
        "store/models.py",
        "class Order(models.Model):\n"
        "    STATUS_CHOICES = [\n"
        "        (\"placed\", \"Placed\"), (\"packed\", \"Packed\"),\n"
        "        (\"shipped\", \"Shipped\"), (\"delivered\", \"Delivered\"),\n"
        "        (\"cancelled\", \"Cancelled\"),\n"
        "    ]\n"
        "    user = models.ForeignKey(\n"
        "        settings.AUTH_USER_MODEL, related_name=\"orders\",\n"
        "        on_delete=models.CASCADE)\n"
        "    order_number = models.CharField(\n"
        "        max_length=20, unique=True, blank=True)\n"
        "    full_name = models.CharField(max_length=120)\n"
        "    email = models.EmailField()\n"
        "    phone = models.CharField(max_length=20)\n"
        "    address = models.TextField()\n"
        "    city = models.CharField(max_length=80)\n"
        "    state = models.CharField(max_length=80)\n"
        "    zip_code = models.CharField(max_length=12)",
        [
            "The address is copied into the order on purpose.",
            "If the user moves later, old orders keep the old address.",
            "Status choices drive the admin dropdown.",
            "The order number is unique for customer support.",
        ],
        why="An order is a legal-ish record of what was promised. It must not "
            "change when a user edits their profile.",
        mistake="Using only a ForeignKey to an Address model and expecting old "
                "orders to keep the old address. Snapshots are intentional.",
        note="Ask: why not just join to the user's profile for the address? "
             "Because the user can move. The order must remember where it was "
             "shipped. This is a real database-design lesson: historical facts "
             "are copied, not referenced.",
    )

    code_slide(
        prs, "04", "Order - money, status and order number",
        "store/models.py",
        "    subtotal = models.DecimalField(\n"
        "        max_digits=10, decimal_places=2, default=0)\n"
        "    shipping = models.DecimalField(\n"
        "        max_digits=10, decimal_places=2, default=0)\n"
        "    tax = models.DecimalField(\n"
        "        max_digits=10, decimal_places=2, default=0)\n"
        "    total = models.DecimalField(\n"
        "        max_digits=10, decimal_places=2, default=0)\n"
        "    status = models.CharField(\n"
        "        max_length=20, choices=STATUS_CHOICES, default=\"placed\")\n"
        "    created_at = models.DateTimeField(auto_now_add=True)\n\n"
        "    def save(self, *args, **kwargs):\n"
        "        if not self.order_number:\n"
        "            self.order_number = \"ORD-\" + uuid4().hex[:8].upper()\n"
        "        super().save(*args, **kwargs)",
        [
            "All four money values are stored, not recomputed later.",
            "The total is the number the customer agreed to pay.",
            "The order number looks like ORD-1CB4FD24.",
            "UUID avoids collisions without a counter table.",
        ],
        why="Recomputing totals from today's prices would rewrite history. "
            "Store what was charged at checkout time.",
        mistake="Using an auto-increment ID as the public order number. It leaks "
                "how many orders you have and is easy to guess.",
        note="Show a real order number from the seeded demo. Explain UUID hex: "
             "8 random characters, uppercase. Ask: why store subtotal, shipping, "
             "tax and total separately? Because the invoice and support team "
             "need the breakdown, not just the final number.",
    )

    code_slide(
        prs, "04", "OrderItem - a snapshot of the product",
        "store/models.py",
        "class OrderItem(models.Model):\n"
        "    order = models.ForeignKey(Order, related_name=\"items\",\n"
        "                              on_delete=models.CASCADE)\n"
        "    product = models.ForeignKey(\n"
        "        Product, related_name=\"order_items\",\n"
        "        on_delete=models.SET_NULL, null=True, blank=True)\n"
        "    product_name = models.CharField(max_length=200)\n"
        "    price = models.DecimalField(max_digits=10, decimal_places=2)\n"
        "    quantity = models.PositiveIntegerField(default=1)\n\n"
        "    @property\n"
        "    def line_total(self):\n"
        "        return self.price * self.quantity",
        [
            "`product` may become NULL if the product is deleted.",
            "`product_name` and `price` keep the order readable forever.",
            "CASCADE: deleting an order deletes its lines.",
            "`line_total` uses the copied price, not today's price.",
        ],
        why="Products get renamed, re-priced and deleted. An old order must "
            "still show exactly what the customer bought.",
        mistake="Showing `item.product.price` in order history. The product may "
                "be gone or re-priced. Show `item.price`.",
        note="This is the most important design idea in the module. Ask: a "
             "product is renamed from Yoga Mat to Eco Yoga Mat. What does an old "
             "order show? The copied product_name, because history is frozen. "
             "That is why we duplicate data here on purpose.",
    )

    table_slide(
        prs, "04", "Migrations: the three commands",
        ["Command", "What it does", "When to run it"],
        [
            ["makemigrations", "Compares models to migrations and writes a new file",
             "After every model change"],
            ["migrate", "Applies pending files to the database",
             "After makemigrations, and on a new machine"],
            ["sqlmigrate store 0001", "Prints the SQL without running it",
             "When you want to see what will happen"],
            ["showmigrations", "Lists applied and pending migrations",
             "When you are lost"],
            ["migrate store 0001", "Moves to a specific migration",
             "Rarely, during debugging"],
        ],
        widths=[3.0, 5.3, 3.7],
        subtitle="Models are the source. Migrations are the history. The database is the result.",
        note="Run all three live: makemigrations, migrate, showmigrations. Then "
             "run sqlmigrate and show the CREATE TABLE statements. Ask: why do we "
             "commit migration files? So teammates can reproduce the same "
             "schema without guessing.",
    )

    code_slide(
        prs, "04", "What a migration file looks like",
        "store/migrations/0001_initial.py (trimmed)",
        "migrations.CreateModel(\n"
        "    name=\"Product\",\n"
        "    fields=[\n"
        "        (\"id\", models.BigAutoField(\n"
        "            auto_created=True, primary_key=True,\n"
        "            serialize=False, verbose_name=\"ID\")),\n"
        "        (\"name\", models.CharField(max_length=200)),\n"
        "        (\"price\", models.DecimalField(\n"
        "            decimal_places=2, max_digits=10)),\n"
        "        (\"stock\", models.PositiveIntegerField(default=0)),\n"
        "    ],\n"
        "    options={\"ordering\": [\"-created_at\"]},\n"
        "),\n"
        "migrations.AddField(\n"
        "    model_name=\"product\",\n"
        "    name=\"category\",\n"
        "    field=models.ForeignKey(...),\n"
        "),",
        [
            "Generated code - do not write it by hand.",
            "Each operation is reversible in most cases.",
            "The file is plain Python and belongs in Git.",
            "Never edit a migration that has already run in production.",
        ],
        why="Reading migrations helps you understand exactly what Django will "
            "do to the database.",
        mistake="Deleting a migration because “it looked messy”. The database "
                "and the history no longer match.",
        note="Open the real 0001_initial.py and scroll. Point out the order of "
             "operations: Category first, then Product with the foreign key. "
             "Django orders operations so dependencies exist. Ask: why is the "
             "file committed? Because it is the recipe for the schema.",
    )

    code_slide(
        prs, "04", "admin.py - the owner's product manager",
        "store/admin.py",
        "@admin.register(Category)\n"
        "class CategoryAdmin(admin.ModelAdmin):\n"
        "    list_display = (\"name\", \"slug\", \"product_count\")\n"
        "    prepopulated_fields = {\"slug\": (\"name\",)}\n"
        "    search_fields = (\"name\",)\n\n"
        "@admin.register(Product)\n"
        "class ProductAdmin(admin.ModelAdmin):\n"
        "    list_display = (\"name\", \"category\", \"price\", \"stock\",\n"
        "                    \"is_active\", \"created_at\")\n"
        "    list_filter = (\"category\", \"is_active\")\n"
        "    list_editable = (\"price\", \"stock\", \"is_active\")\n"
        "    search_fields = (\"name\", \"description\")\n"
        "    prepopulated_fields = {\"slug\": (\"name\",)}\n"
        "    readonly_fields = (\"created_at\", \"updated_at\")",
        [
            "`list_display` chooses the columns.",
            "`list_filter` adds a sidebar of filters.",
            "`list_editable` lets the owner edit inline.",
            "`prepopulated_fields` fills the slug while typing.",
        ],
        why="The owner needs to add products without touching code. Twenty lines "
            "of configuration replace a whole admin panel.",
        mistake="Forgetting `@admin.register(Model)`. The model simply does not "
                "appear in /admin/.",
        note="Open /admin/store/product/ and demonstrate: add a product, edit "
             "price inline, filter by category, search by name. Then show that "
             "the slug fills itself. Ask: which line would you change to add a "
             "rating column? list_display, after adding the model field.",
    )

    code_slide(
        prs, "04", "admin.py - orders with line items",
        "store/admin.py",
        "class OrderItemInline(admin.TabularInline):\n"
        "    model = OrderItem\n"
        "    extra = 0\n"
        "    can_delete = False\n"
        "    readonly_fields = (\"product\", \"product_name\", \"price\",\n"
        "                       \"quantity\", \"line_total\")\n\n"
        "@admin.register(Order)\n"
        "class OrderAdmin(admin.ModelAdmin):\n"
        "    list_display = (\"order_number\", \"user\", \"total\",\n"
        "                    \"status\", \"created_at\")\n"
        "    list_filter = (\"status\", \"created_at\")\n"
        "    list_editable = (\"status\",)\n"
        "    inlines = [OrderItemInline]\n"
        "    readonly_fields = (\"order_number\", \"subtotal\", \"shipping\",\n"
        "                       \"tax\", \"total\", \"created_at\")",
        [
            "An inline shows child rows inside the parent page.",
            "The owner sees exactly what was ordered.",
            "Money fields are readonly: never edit history.",
            "Status stays editable: that is the fulfilment workflow.",
        ],
        why="A support person can open one order and see the address, items, "
            "totals and status without writing a query.",
        mistake="Making price editable in the inline. A typo silently rewrites "
                "what the customer was charged.",
        note="Open a seeded order in admin. Show the inline items, the readonly "
             "money fields and the editable status. Change status to Packed and "
             "save. Ask: why is the order number readonly? Because it is the "
             "public reference and must never change.",
    )

    screenshot_slide(
        prs, "04", "Demo checkpoint - add a product",
        "http://127.0.0.1:8000/admin/store/product/add/",
        "The Django admin product form, with slug prepopulated.",
        [
            "Log in as admin / Admin@123.",
            "Add a category if none exists.",
            "Add a product with price and stock.",
            "Use an image_url or upload a photo.",
            "Save and confirm it appears on /shop/.",
            "Edit price inline in the product list.",
        ],
        note="This is the first hands-on checkpoint. Walk the room. Common "
             "issues: the category dropdown is empty (create a category first), "
             "the image does not show (wrong URL or media not served), the "
             "product is hidden (is_active unticked). Ask interns to add a "
             "product of their own and find it in the shop.",
    )


# ---------------------------------------------------------------------------
# Module 5 - URLs and views
# ---------------------------------------------------------------------------
def module_5(prs):
    section(prs, "05", "URLs and views",
            "Turn a web address into a Python function, fetch the right data, "
            "and choose the right response.", "Days 7-8", "05")

    table_slide(
        prs, "05", "URL patterns are a matching game",
        ["Pattern", "Matches", "Converter"],
        [
            ["\"\"", "/", "exact empty path"],
            ["shop/", "/shop/", "literal text"],
            ["shop/category/<slug:category_slug>/", "/shop/category/home-living/", "slug"],
            ["product/<slug:slug>/", "/product/yoga-mat/", "slug"],
            ["cart/add/<int:product_id>/", "/cart/add/12/", "int"],
            ["orders/<int:pk>/", "/orders/7/", "int"],
        ],
        widths=[5.3, 4.2, 2.5],
        subtitle="Django tries patterns top to bottom and stops at the first match.",
        note="Explain converters: int only accepts digits, slug accepts letters, "
             "numbers, hyphens and underscores, str accepts anything except a "
             "slash. Ask: why is product/<slug> better than product/<str>? "
             "Because a slug cannot contain a slash and is URL-safe by design.",
    )

    full_code_slide(
        prs, "05", "The complete store/urls.py", "store/urls.py",
        "urlpatterns = [\n"
        "    path(\"\", views.home, name=\"home\"),\n\n"
        "    path(\"shop/\", views.product_list, name=\"product_list\"),\n"
        "    path(\"shop/category/<slug:category_slug>/\", views.product_list,\n"
        "         name=\"product_list_by_category\"),\n"
        "    path(\"product/<slug:slug>/\", views.product_detail,\n"
        "         name=\"product_detail\"),\n\n"
        "    path(\"cart/\", views.cart_view, name=\"cart\"),\n"
        "    path(\"cart/add/<int:product_id>/\", views.add_to_cart,\n"
        "         name=\"add_to_cart\"),\n"
        "    path(\"cart/update/<int:item_id>/\", views.update_cart,\n"
        "         name=\"update_cart\"),\n"
        "    path(\"cart/remove/<int:item_id>/\", views.remove_from_cart,\n"
        "         name=\"remove_from_cart\"),\n\n"
        "    path(\"checkout/\", views.checkout, name=\"checkout\"),\n"
        "    path(\"order/success/<str:order_number>/\", views.order_success,\n"
        "         name=\"order_success\"),\n"
        "    path(\"orders/\", views.order_history, name=\"order_history\"),\n"
        "    path(\"orders/<int:pk>/\", views.order_detail, name=\"order_detail\"),\n\n"
        "    path(\"register/\", views.register, name=\"register\"),\n"
        "    path(\"login/\", views.login_view, name=\"login\"),\n"
        "    path(\"logout/\", views.logout_view, name=\"logout\"),\n\n"
        "    path(\"dashboard/\", views.dashboard, name=\"dashboard\"),\n"
        "]",
        lang="python",
        note="Do not read every line. Group them: catalog, cart, checkout, auth, "
             "dashboard. Point out that two patterns reuse product_list - the "
             "same view with and without a category. Ask: which pattern handles "
             "/product/yoga-mat/? The product/<slug:slug>/ line.",
    )

    code_slide(
        prs, "05", "name= is why templates never hard-code URLs",
        "store/urls.py + templates",
        "path(\"product/<slug:slug>/\", views.product_detail,\n"
        "     name=\"product_detail\"),\n\n"
        "# In Python:\n"
        "from django.urls import reverse\n"
        "reverse(\"product_detail\", args=[product.slug])\n\n"
        "# In a template:\n"
        "{% url 'product_detail' product.slug %}\n\n"
        "# In a redirect:\n"
        "return redirect(\"cart\")",
        [
            "The name is a stable label for a URL shape.",
            "`reverse()` turns a name + arguments into a path.",
            "`{% url %}` does the same inside HTML.",
            "`redirect(\"cart\")` avoids hard-coding /cart/.",
        ],
        why="Change `shop/` to `catalogue/` once in urls.py and every link "
            "follows. No search-and-replace.",
        mistake="Two patterns with the same name. Django picks one and the other "
                "becomes unreachable through `{% url %}`.",
        note="Show a template that uses {% url %} and then temporarily rename a "
             "path in urls.py. Refresh: the link still works because the name did "
             "not change. Revert. Ask: what error appears if the name is wrong? "
             "NoReverseMatch.",
    )

    code_slide(
        prs, "05", "Your first view: home()",
        "store/views.py",
        "def home(request):\n"
        "    products = Product.objects.filter(is_active=True)[:8]\n"
        "    categories = Category.objects.all()\n"
        "    return render(\n"
        "        request,\n"
        "        \"store/home.html\",\n"
        "        {\"products\": products, \"categories\": categories},\n"
        "    )",
        [
            "Every view takes `request` as its first argument.",
            "`filter(is_active=True)` hides drafts.",
            "The slice `[:8]` becomes SQL LIMIT 8.",
            "The dict is the context the template receives.",
        ],
        why="A view is a small function: ask the models for data, hand it to a "
            "template, return the rendered HTML.",
        mistake="Returning a QuerySet instead of a rendered response. The browser "
                "expects HTML or a redirect.",
        note="Show the SQL with `print(products.query)` in the shell if useful. "
             "Explain lazy evaluation: the query runs when the template loops "
             "over it. Ask: why filter is_active here and not in the template? "
             "Because hidden products must never reach the page.",
    )

    code_slide(
        prs, "05", "product_list() - filter by category and search",
        "store/views.py",
        "def product_list(request, category_slug=None):\n"
        "    products = Product.objects.filter(is_active=True)\n"
        "    category = None\n\n"
        "    if category_slug:\n"
        "        category = get_object_or_404(Category, slug=category_slug)\n"
        "        products = products.filter(category=category)\n\n"
        "    query = request.GET.get(\"q\", \"\").strip()\n"
        "    if query:\n"
        "        products = products.filter(\n"
        "            Q(name__icontains=query)\n"
        "            | Q(description__icontains=query)\n"
        "            | Q(category__name__icontains=query)\n"
        "        )\n"
        "    # sorting and pagination continue below",
        [
            "One view handles both /shop/ and /shop/category/...",
            "`category_slug` is None when the URL has no category.",
            "`Q` builds an OR search across three columns.",
            "`icontains` is a case-insensitive LIKE.",
        ],
        why="Search and filtering are the difference between a product list and "
            "a usable shop.",
        mistake="Using `filter(name__contains=query)` - it is case-sensitive in "
                "PostgreSQL. Use `icontains`.",
        note="Demo search: type headphones, then a category name, then nonsense. "
             "Show that the query is in the URL as ?q=. Ask: why search the "
             "category name too? So typing Electronics finds all electronics. "
             "This is a small UX decision with big impact.",
    )

    code_slide(
        prs, "05", "product_list() - sorting and pagination",
        "store/views.py",
        "    sort = request.GET.get(\"sort\", \"newest\")\n"
        "    sort_map = {\n"
        "        \"newest\": \"-created_at\",\n"
        "        \"price_asc\": \"price\",\n"
        "        \"price_desc\": \"-price\",\n"
        "        \"name\": \"name\",\n"
        "    }\n"
        "    products = products.order_by(\n"
        "        sort_map.get(sort, \"-created_at\"))\n\n"
        "    paginator = Paginator(products, 9)\n"
        "    page_obj = paginator.get_page(request.GET.get(\"page\"))\n\n"
        "    return render(request, \"store/product_list.html\", {\n"
        "        \"page_obj\": page_obj, \"category\": category,\n"
        "        \"query\": query, \"sort\": sort,\n"
        "    })",
        [
            "The sort map whitelists allowed orderings.",
            "Never pass raw GET input to order_by().",
            "`Paginator` splits the queryset into pages of 9.",
            "`get_page` handles missing or invalid page numbers safely.",
        ],
        why="A whitelist prevents errors and injection through the sort "
            "parameter. Pagination keeps the page fast as the catalogue grows.",
        mistake="`order_by(request.GET[\"sort\"])`. A malicious or mistyped value "
                "causes a FieldError.",
        note="Click the sort links and watch the URL change. Then try "
             "?sort=../../etc and see it fall back safely. Explain that "
             "whitelisting is a security habit, not just a nicety. Ask: what "
             "does get_page do with page=999? Returns the last page.",
    )

    code_slide(
        prs, "05", "product_detail() - one product or 404",
        "store/views.py",
        "def product_detail(request, slug):\n"
        "    product = get_object_or_404(\n"
        "        Product.objects.select_related(\"category\"),\n"
        "        slug=slug,\n"
        "        is_active=True,\n"
        "    )\n"
        "    related = (\n"
        "        Product.objects\n"
        "        .filter(category=product.category, is_active=True)\n"
        "        .exclude(pk=product.pk)[:4]\n"
        "    )\n"
        "    return render(\n"
        "        request, \"store/product_detail.html\",\n"
        "        {\"product\": product, \"related\": related})",
        [
            "`get_object_or_404` returns a clean 404, not a crash.",
            "`is_active=True` hides drafts from direct links too.",
            "`select_related` joins the category in one query.",
            "Related products exclude the current product.",
        ],
        why="A product page must be safe to share. If it is hidden or missing, "
            "the visitor sees a 404 page, not a stack trace.",
        mistake="Using `Product.objects.get(slug=slug)`. A missing slug raises "
                "DoesNotExist and becomes a 500 error.",
        note="Open a valid product, then a fake slug. Show the 404 page. Explain "
             "the difference between 404 and 500: one is “not found”, the other "
             "is “we broke”. Ask: why is select_related useful here? It avoids a "
             "second query for the category name.",
    )

    two_col_cards(
        prs, "05", "Three responses: render, redirect, HttpResponse",
        ("RENDER", "Show a page",
         ["`return render(request, template, context)`",
          "Runs the template engine",
          "Returns HTML with status 200",
          "Used by home, list, detail, cart",
          "The context dict is the template's data"]),
        ("REDIRECT", "Send the browser elsewhere",
         ["`return redirect(\"cart\")`",
          "Returns status 302 + Location header",
          "The browser makes a second request",
          "Used after POST to prevent resubmission",
          "The pattern is POST → redirect → GET"]),
        subtitle="HttpResponse is the raw option: return HttpResponse(\"hello\") for a tiny test.",
        note="The POST-redirect-GET pattern is the key idea. If checkout returned "
             "HTML directly, refreshing would resubmit the order. Redirect after "
             "success. Ask: why does add_to_cart redirect to the cart instead of "
             "rendering it? So refresh does not add the item again.",
    )

    code_slide(
        prs, "05", "The staff dashboard view",
        "store/views.py",
        "@login_required\n"
        "def dashboard(request):\n"
        "    if not request.user.is_staff:\n"
        "        raise PermissionDenied\n\n"
        "    total_products = Product.objects.filter(\n"
        "        is_active=True).count()\n"
        "    total_orders = Order.objects.count()\n"
        "    pending_orders = Order.objects.filter(\n"
        "        status=\"placed\").count()\n"
        "    revenue = (\n"
        "        Order.objects.exclude(status=\"cancelled\")\n"
        "        .aggregate(total=Sum(\"total\"))[\"total\"]\n"
        "        or Decimal(\"0.00\")\n"
        "    )\n"
        "    low_stock = Product.objects.filter(\n"
        "        is_active=True, stock__lte=5).order_by(\"stock\")[:10]",
        [
            "`@login_required` blocks anonymous visitors first.",
            "`is_staff` separates the owner from customers.",
            "`aggregate(Sum(...))` returns one number from many rows.",
            "`stock__lte=5` is the low-stock rule.",
        ],
        why="A shop owner needs a five-second answer to: how are we doing, and "
            "what needs attention?",
        mistake="Checking `is_superuser` instead of `is_staff`. Staff is the "
                "right flag for “can open the dashboard”.",
        note="Log in as demo and open /dashboard/ to show the 403. Then log in as "
             "admin and show the KPIs. Ask: why exclude cancelled orders from "
             "revenue? Because that money was never earned. This is a business "
             "rule expressed in one line of code.",
    )


# ---------------------------------------------------------------------------
# Module 6 - Templates, static, Bootstrap
# ---------------------------------------------------------------------------
def module_6(prs):
    section(prs, "06", "Templates, static, Bootstrap",
            "Turn data into pages, share one layout across the shop, and make "
            "it look like a real store without writing much CSS.", "Days 9-12", "06")

    # Inheritance diagram
    s = new(prs)
    y = header(s, "06", "Template inheritance: write the shell once",
               "base.html holds the navbar, messages and footer. Children fill blocks.")
    rect(s, 4.35, y + 0.15, 4.6, 1.35, fill=INK, line=None, radius=0.08)
    text(s, 4.55, y + 0.32, 4.2, 0.28, "base.html", size=14, color=PAPER,
         bold=True, align=PP_ALIGN.CENTER)
    text(s, 4.55, y + 0.72, 4.2, 0.55,
         "navbar · messages · {% block content %} · footer",
         size=10, color=SAND, align=PP_ALIGN.CENTER)
    children = [
        (1.00, "home.html", "hero + featured"),
        (4.35, "product_list.html", "grid + filters"),
        (7.70, "cart.html", "table + totals"),
        (11.05, "dashboard.html", "KPIs + tables"),
    ]
    for x, name, sub in children:
        cx = min(x, 10.85)
        rect(s, cx, y + 2.65, 2.45, 1.25, fill=WHITE, line=LINE, radius=0.08)
        text(s, cx + 0.15, y + 2.82, 2.15, 0.28, name, size=10.5, color=INK,
             bold=True, align=PP_ALIGN.CENTER)
        text(s, cx + 0.15, y + 3.15, 2.15, 0.45, sub, size=8.5, color=MUTED,
             align=PP_ALIGN.CENTER)
        arrow(s, cx + 1.22, y + 2.62, 6.65, y + 1.55)
    callout(s, 0.65, y + 4.35, 12.03, 0.95, "The payoff",
            "Change the navbar or footer once, and all ten pages update. "
            "Children only describe what is different.", tone="amber")
    footer(s, "06", len(prs.slides))
    notes(s, "Draw the parent-child idea: base.html is a picture frame, each page "
             "is the photo inside. `{% extends %}` must be the first tag. "
             "Children cannot add content outside blocks. Ask: where would you "
             "put a page-specific CSS file? Inside a {% block extra_css %} that "
             "base defines.")

    code_slide(
        prs, "06", "base.html - the skeleton",
        "templates/base.html",
        "{% load static %}\n"
        "<!doctype html>\n"
        "<html lang=\"en\">\n"
        "<head>\n"
        "  <title>{% block title %}Verdia Store{% endblock %}</title>\n"
        "  <link href=\"...bootstrap.min.css\" rel=\"stylesheet\">\n"
        "  <link href=\"{% static 'css/style.css' %}\" rel=\"stylesheet\">\n"
        "</head>\n"
        "<body>\n"
        "  <nav class=\"navbar navbar-dark bg-dark\">...</nav>\n"
        "  <main class=\"container py-4\">\n"
        "    {% block content %}{% endblock %}\n"
        "  </main>\n"
        "  <footer>...</footer>\n"
        "</body>\n"
        "</html>",
        [
            "`{% load static %}` enables the static tag.",
            "`{% block title %}` lets each page set its tab title.",
            "Bootstrap loads from a CDN - no build step.",
            "Our CSS loads last so it can override Bootstrap.",
        ],
        why="One shell means the shop feels consistent and a redesign is one "
            "file, not twelve.",
        mistake="Putting page content directly in base.html. Every page would "
                "show it.",
        lang="html",
        note="Open base.html in the editor and point at the two blocks. Explain "
             "CDN: the Bootstrap file is fetched from jsDelivr, so the project "
             "needs internet on first load. Ask: why load style.css after "
             "Bootstrap? Later rules win in CSS, so ours can override.")
    code_slide(
        prs, "06", "The navbar: search, categories, cart badge",
        "templates/base.html",
        "<nav class=\"navbar navbar-expand-lg navbar-dark bg-dark sticky-top\">\n"
        "  <div class=\"container\">\n"
        "    <a class=\"navbar-brand fw-bold\" href=\"{% url 'home' %}\">VERDIA</a>\n"
        "    <form class=\"d-flex\" action=\"{% url 'product_list' %}\">\n"
        "      <input name=\"q\" value=\"{{ request.GET.q }}\"\n"
        "             placeholder=\"Search products\" class=\"form-control\">\n"
        "      <button class=\"btn btn-outline-light\"><i class=\"bi bi-search\"></i></button>\n"
        "    </form>\n"
        "    <ul class=\"navbar-nav ms-auto\">\n"
        "      {% for category in nav_categories %}\n"
        "        <li><a href=\"{{ category.get_absolute_url }}\">{{ category.name }}</a></li>\n"
        "      {% endfor %}\n"
        "      <a href=\"{% url 'cart' %}\" class=\"nav-link\">\n"
        "        <i class=\"bi bi-bag\"></i> Cart\n"
        "        <span class=\"badge bg-warning text-dark\">{{ cart_count }}</span>\n"
        "      </a>\n"
        "    </ul>\n"
        "  </div>\n"
        "</nav>",
        [
            "The search form GETs to the product list.",
            "`nav_categories` comes from the context processor.",
            "`category.get_absolute_url` comes from the model.",
            "The cart badge is live on every page.",
        ],
        why="The navbar is the shop's map. It must know the categories and the "
            "cart without every view passing them.",
        mistake="Hard-coding category links. Add a category and the navbar goes "
                "stale.",
        lang="html",
        note="Show the navbar in the browser and click a category. Then add a "
             "category in admin and refresh - it appears automatically. That is "
             "the context processor at work. Ask: where does cart_count come "
             "from? The store_extras function we will read next.",
    )

    table_slide(
        prs, "06", "Template tags you will actually use",
        ["Tag", "Purpose", "Example"],
        [
            ["{% extends %}", "Inherit a layout", "{% extends \"base.html\" %}"],
            ["{% block %}", "Fill or define a section", "{% block content %}"],
            ["{% include %}", "Insert a partial", "{% include \"store/_product_card.html\" %}"],
            ["{% url %}", "Build a URL by name", "{% url 'cart' %}"],
            ["{% static %}", "Link a static file", "{% static 'css/style.css' %}"],
            ["{% csrf_token %}", "Security token for POST", "inside every form"],
            ["{% for %}", "Loop over a queryset", "{% for product in products %}"],
            ["{% if %}", "Conditional display", "{% if product.in_stock %}"],
            ["{{ value|filter }}", "Format a value", "{{ price|floatformat:2 }}"],
        ],
        widths=[3.1, 4.4, 4.5],
        subtitle="These nine tags cover almost the entire project.",
        note="Do not read all nine. Demonstrate the four that cause bugs: url, "
             "csrf_token, static and include. Ask them to find one example of "
             "each in the templates folder. The rest they will absorb by "
             "copying patterns.",
    )

    code_slide(
        prs, "06", "The context processor: data on every page",
        "store/context_processors.py",
        "def store_extras(request):\n"
        "    cart_count = 0\n"
        "    if request.user.is_authenticated:\n"
        "        cart_count = (\n"
        "            CartItem.objects.filter(user=request.user)\n"
        "            .aggregate(total=Sum(\"quantity\"))[\"total\"]\n"
        "            or 0\n"
        "        )\n\n"
        "    return {\n"
        "        \"cart_count\": cart_count,\n"
        "        \"nav_categories\": Category.objects.all(),\n"
        "        \"SHIPPING_FEE\": settings.SHIPPING_FEE,\n"
        "        \"FREE_SHIPPING_ABOVE\": settings.FREE_SHIPPING_ABOVE,\n"
        "    }",
        [
            "Runs for every request that renders a template.",
            "The dict is merged into every template context.",
            "Anonymous visitors get a zero badge.",
            "Shop rules are exposed without hard-coding them.",
        ],
        why="The navbar and footer need data on every page. Passing it from every "
            "view would be repetitive and easy to forget.",
        mistake="Doing heavy queries here. It runs on every page, so keep it "
                "small. Two cheap queries are fine; a report is not.",
        note="Explain the trade-off: context processors are convenient but run "
             "everywhere. Ask: what would you add here? A wishlist count, a site "
             "announcement, the current year. What would you NOT add? A list of "
             "every order - too heavy.",
    )

    code_slide(
        prs, "06", "A reusable partial: _product_card.html",
        "templates/store/_product_card.html",
        "<div class=\"card product-card h-100\">\n"
        "  <a href=\"{{ product.get_absolute_url }}\">\n"
        "    <img src=\"{{ product.get_image_url }}\"\n"
        "         class=\"card-img-top\" alt=\"{{ product.name }}\">\n"
        "  </a>\n"
        "  <div class=\"card-body d-flex flex-column\">\n"
        "    <small class=\"text-muted\">{{ product.category.name }}</small>\n"
        "    <h3 class=\"h6\">{{ product.name }}</h3>\n"
        "    <span class=\"fw-bold\">₹{{ product.price|floatformat:0 }}</span>\n"
        "    {% if product.discount_percent %}\n"
        "      <span class=\"badge bg-success\">\n"
        "        {{ product.discount_percent }}% off\n"
        "      </span>\n"
        "    {% endif %}\n"
        "    {% if product.in_stock %}\n"
        "      <form method=\"post\" action=\"{% url 'add_to_cart' product.id %}\">\n"
        "        {% csrf_token %}\n"
        "        <button class=\"btn btn-dark btn-sm\">Add to cart</button>\n"
        "      </form>\n"
        "    {% endif %}\n"
        "  </div>\n"
        "</div>",
        [
            "A partial expects a `product` variable.",
            "The whole card is driven by model properties.",
            "Every POST form includes `{% csrf_token %}`.",
            "Include it from home, list and detail pages.",
        ],
        why="One card design, reused everywhere. Fix a bug once and all product "
            "grids improve.",
        mistake="Forgetting the csrf token in the add form. Django returns 403 "
                "and the button seems broken.",
        lang="html",
        note="Open home.html and product_list.html and point at the include. "
             "Change the button text in the partial once, refresh both pages. "
             "Ask: why does the partial not extend base.html? Because it is a "
             "fragment, not a page.",
    )

    code_slide(
        prs, "06", "The home page: hero + loops",
        "templates/store/home.html",
        "{% extends \"base.html\" %}\n"
        "{% block content %}\n"
        "<section class=\"hero p-4 p-lg-5 mb-5\">\n"
        "  <span class=\"badge bg-warning text-dark\">New season</span>\n"
        "  <h1 class=\"display-4 fw-bold\">\n"
        "    Thoughtful things for everyday life.\n"
        "  </h1>\n"
        "  <a href=\"{% url 'product_list' %}\" class=\"btn btn-dark btn-lg\">\n"
        "    Shop all products\n"
        "  </a>\n"
        "</section>\n\n"
        "{% for product in products %}\n"
        "  <div class=\"col-6 col-md-4 col-lg-3\">\n"
        "    {% include \"store/_product_card.html\" %}\n"
        "  </div>\n"
        "{% empty %}\n"
        "  <p>No products yet. Add some in the Django admin.</p>\n"
        "{% endfor %}\n"
        "{% endblock %}",
        [
            "`{% extends %}` must be the first tag.",
            "Blocks are the only places content can go.",
            "`{% empty %}` handles an empty queryset gracefully.",
            "Bootstrap columns: 2 on phone, 4 on desktop.",
        ],
        why="The home page sells the shop in one screen: promise, categories, "
            "featured products, trust badges.",
        mistake="Writing HTML before `{% extends %}`. Django renders it outside "
                "the layout and the page looks broken.",
        lang="html",
        note="Show the page at desktop and mobile width. Point out col-6 -> two "
             "cards per row on a phone. Ask: what does {% empty %} protect "
             "against? A brand-new shop with no products, which is exactly the "
             "state after migrate.",
    )

    code_slide(
        prs, "06", "The design layer: style.css",
        "static/css/style.css",
        ":root {\n"
        "  --verdia-ink: #1d1d1b;\n"
        "  --verdia-paper: #f7f5f0;\n"
        "  --verdia-sand: #e9e2d6;\n"
        "}\n\n"
        "body {\n"
        "  background: var(--verdia-paper);\n"
        "  color: var(--verdia-ink);\n"
        "  font-family: system-ui, \"Segoe UI\", Roboto, sans-serif;\n"
        "}\n\n"
        ".hero {\n"
        "  background: linear-gradient(120deg,\n"
        "      #ebe4d7 0%, #f6f1e8 55%, #e3eadf 100%);\n"
        "  border-radius: 1.75rem;\n"
        "}\n\n"
        ".product-card:hover {\n"
        "  transform: translateY(-3px);\n"
        "  box-shadow: 0 .75rem 1.5rem rgba(0,0,0,.08);\n"
        "}",
        [
            "CSS variables keep the palette consistent.",
            "Warm paper + near-black ink = the Verdia look.",
            "The hero uses a soft three-stop gradient.",
            "Hover lift is 3px and a soft shadow - subtle, not flashy.",
        ],
        why="Bootstrap gives structure; 80 lines of CSS give the shop a "
            "personality that does not look like default Bootstrap.",
        mistake="Fighting Bootstrap with heavy overrides. Change variables and a "
                "few classes; leave the grid alone.",
        lang="text",
        note="Toggle the CSS file off in DevTools and show the page revert to "
             "plain Bootstrap. That is the value of the small design layer. Ask: "
             "why use CSS variables? One palette, used everywhere, easy to "
             "retheme.",
    )

    screenshot_slide(
        prs, "06", "Checkpoint - build the three storefront pages",
        "http://127.0.0.1:8000/shop/",
        "Home → shop grid → product detail, all using the same base.",
        [
            "Home shows hero + 8 products.",
            "Shop shows 9 products + pagination.",
            "Search filters by name/description.",
            "Category links filter the grid.",
            "Detail shows image, price, stock.",
            "Add to cart redirects to login if guest.",
        ],
        note="This is a big checkpoint. Do not move on until all three pages "
             "render. Common issues: images broken (URL typo), price shows many "
             "decimals (missing floatformat), pagination missing (fewer than 10 "
             "products). Ask interns to screenshot their home page and post it.",
    )


# ---------------------------------------------------------------------------
# Module 7 - Accounts
# ---------------------------------------------------------------------------
def module_7(prs):
    section(prs, "07", "Accounts and login",
            "Use Django's built-in user system, add a friendly register form, "
            "and protect pages without writing a password system.", "Days 13-14", "07")

    # Auth flow
    s = new(prs)
    y = header(s, "07", "How login works under the hood",
               "Django never stores your password. It stores a hash and a session.")
    flow(s, [
        ("Register", "username + email + password"),
        ("Hash", "PBKDF2 / Argon2 one-way hash"),
        ("User row", "auth_user table"),
        ("Login", "check hash + create session"),
        ("Session", "cookie: sessionid=..."),
        ("Protected page", "@login_required reads session"),
    ], y + 0.30, height=1.35)
    callout(s, 0.65, y + 2.25, 12.03, 0.95, "The key idea",
            "A password is never decrypted. Login re-hashes what you typed and "
            "compares hashes. The cookie only carries a random session key.",
            tone="sage")
    footer(s, "07", len(prs.slides))
    notes(s, "This is a security literacy slide. Explain hashing with a meat "
             "grinder analogy: you cannot turn mince back into a steak. Django "
             "compares hashes, not passwords. The session cookie is a random key "
             "that points at a server-side session row. Ask: if someone steals "
             "the database, do they see passwords? No, only hashes.")

    code_slide(
        prs, "07", "RegisterForm - extend UserCreationForm",
        "store/forms.py",
        "class RegisterForm(UserCreationForm):\n"
        "    email = forms.EmailField(required=True)\n\n"
        "    class Meta:\n"
        "        model = User\n"
        "        fields = [\"username\", \"email\",\n"
        "                  \"password1\", \"password2\"]\n\n"
        "    def __init__(self, *args, **kwargs):\n"
        "        super().__init__(*args, **kwargs)\n"
        "        for field in self.fields.values():\n"
        "            field.widget.attrs.update(\n"
        "                {\"class\": \"form-control\"})",
        [
            "Django already has a User model and password rules.",
            "`UserCreationForm` handles hashing and validation.",
            "We add email and Bootstrap classes.",
            "`password1` / `password2` must match.",
        ],
        why="Never build authentication from scratch for a learning project. "
            "Django's implementation is tested and secure.",
        mistake="Adding a raw `password = CharField()` and saving it as plain "
                "text. Use `set_password()` or UserCreationForm.",
        note="Show the default UserCreationForm fields and then our additions. "
             "Explain the Meta inner class: it tells the form which model and "
             "fields to use. Ask: where do password rules come from? Django's "
             "AUTH_PASSWORD_VALIDATORS in settings.",
    )

    code_slide(
        prs, "07", "Adding a unique email rule",
        "store/forms.py",
        "    def clean_email(self):\n"
        "        email = self.cleaned_data[\"email\"].lower()\n"
        "        if User.objects.filter(\n"
        "                email__iexact=email).exists():\n"
        "            raise forms.ValidationError(\n"
        "                \"An account with this email \"\n"
        "                \"already exists.\")\n"
        "        return email",
        [
            "`clean_<field>` validates one field.",
            "`cleaned_data` holds the safe, converted value.",
            "`iexact` ignores case: A@x.com = a@x.com.",
            "Return the cleaned value or Django loses it.",
        ],
        why="Usernames are unique by default; emails are not. The shop wants one "
            "account per email for order history.",
        mistake="Forgetting to `return email`. The field becomes None and the "
                "user is saved without an email.",
        note="Try registering the same email twice in different cases. Show the "
             "friendly error. Ask: why lowercase before saving? Consistency. If "
             "you store A@x.com and a@x.com, the unique check is harder. This is "
             "a form-level rule, not a database constraint.",
    )

    code_slide(
        prs, "07", "LoginForm - username or email",
        "store/forms.py",
        "class LoginForm(AuthenticationForm):\n"
        "    def __init__(self, *args, **kwargs):\n"
        "        super().__init__(*args, **kwargs)\n"
        "        for field in self.fields.values():\n"
        "            field.widget.attrs.update(\n"
        "                {\"class\": \"form-control\"})\n\n"
        "    def clean(self):\n"
        "        identifier = self.cleaned_data.get(\"username\")\n"
        "        if identifier and \"@\" in identifier:\n"
        "            user = User.objects.filter(\n"
        "                email__iexact=identifier).first()\n"
        "            if user:\n"
        "                self.cleaned_data[\"username\"] = user.username\n"
        "        return super().clean()",
        [
            "`AuthenticationForm` checks the password.",
            "We translate an email into its username first.",
            "Then the parent class does the real authentication.",
            "Bootstrap classes make the inputs match the site.",
        ],
        why="People remember emails, not usernames. One extra step makes login "
            "feel modern without changing Django's security.",
        mistake="Calling `authenticate()` yourself and forgetting to call "
                "`login()` afterwards. The form handles both correctly here.",
        note="Demonstrate logging in with demo@verdia.test and with demo. Both "
             "work. Ask: does this leak whether an email exists? The form still "
             "requires the correct password, so the timing is the only signal. "
             "For a teaching shop this is acceptable; production may need more "
             "care.",
    )

    code_slide(
        prs, "07", "The register and login views",
        "store/views.py",
        "def register(request):\n"
        "    if request.user.is_authenticated:\n"
        "        return redirect(\"home\")\n"
        "    if request.method == \"POST\":\n"
        "        form = RegisterForm(request.POST)\n"
        "        if form.is_valid():\n"
        "            user = form.save()\n"
        "            login(request, user)\n"
        "            return redirect(\"home\")\n"
        "    else:\n"
        "        form = RegisterForm()\n"
        "    return render(request, \"store/register.html\",\n"
        "                  {\"form\": form})",
        [
            "One view handles GET (show form) and POST (submit).",
            "`form.is_valid()` runs all field and form validation.",
            "`form.save()` creates the user with a hashed password.",
            "`login()` starts the session immediately.",
        ],
        why="The GET/POST pattern is the backbone of every form in Django. "
            "Register, login, checkout all use it.",
        mistake="Rendering the template without passing `form`. The page shows "
                "empty inputs and no errors.",
        note="Trace a registration: GET shows the form, POST validates, saves, "
             "logs in, redirects. Ask: why redirect after success instead of "
             "rendering home directly? POST-redirect-GET. Refresh would "
             "otherwise resubmit the form.",
    )

    code_slide(
        prs, "07", "Protecting pages and logging out",
        "store/views.py + templates",
        "@login_required\n"
        "def cart_view(request):\n"
        "    ...\n\n"
        "# logout must be POST, never a GET link:\n"
        "@require_POST\n"
        "def logout_view(request):\n"
        "    logout(request)\n"
        "    return redirect(\"home\")\n\n"
        "# In base.html, every form has:\n"
        "<form method=\"post\" action=\"{% url 'logout' %}\">\n"
        "  {% csrf_token %}\n"
        "  <button type=\"submit\">Logout</button>\n"
        "</form>",
        [
            "`@login_required` redirects guests to LOGIN_URL.",
            "The `?next=` parameter returns them after login.",
            "Logout is POST to prevent link-preloading attacks.",
            "CSRF tokens stop cross-site form submissions.",
        ],
        why="Protection belongs on the view, not the template. Hiding a button "
            "is not security.",
        mistake="Only hiding the cart link for guests. They can still type "
                "/cart/ - the view must enforce login.",
        note="Open /cart/ in a private window and watch the redirect to "
             "/login/?next=/cart/. Log in and land back on the cart. Ask: can a "
             "user bypass @login_required by editing HTML? No - the check runs "
             "on the server before the view body.",
    )
