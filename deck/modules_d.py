"""Modules 12-13: command playbook and file-by-file build order."""
from theme import (
    AMBER, BLUE, GREEN, INK, MUTED, PAPER, SAGE, SAND, WHITE,
    bullets, callout, cards_slide, code_slide, flow, footer, header,
    new, notes, section, table_slide, text,
)


# ---------------------------------------------------------------------------
# Module 12 - Command playbook
# ---------------------------------------------------------------------------
def module_12(prs):
    section(prs, "12", "Command playbook",
            "Every command in the course: what it does, why it exists, what "
            "success looks like, and the order to type it in.",
            "Reference", "12")

    code_slide(
        prs, "12", "How to read any command",
        "PowerShell",
        r"""python        manage.py   makemigrations   store   --dry-run
program       entry file  action           target  option

# 1. Run from the folder that contains manage.py.
# 2. Activate .venv before any python or pip command.
# 3. Options start with -- and change behaviour.""",
        [
            "`program` - the tool that runs: python, powershell or psql.",
            "`entry file` - manage.py loads this project's settings.",
            "`action` - the subcommand: runserver, migrate, test.",
            "`target` - what it acts on, usually an app name.",
            "`option` - an optional switch such as --dry-run.",
        ],
        why="A command is a sentence. Once you can name the parts, you can "
            "read a new command instead of memorising it.",
        mistake="Running `python manage.py ...` from inside `store/`. The file "
                "is in the project root, next to `requirements.txt`.",
        lang="text",
        note="Write one command on the board and label the five parts. Then ask "
             "interns to label `python manage.py migrate --noinput` themselves. "
             "Most command errors are not Django errors: they are the wrong "
             "folder, an inactive venv, or a missing option.",
    )

    code_slide(
        prs, "12", "Setup commands: empty folder to running project",
        "PowerShell",
        r"""# 1. Check the interpreter (once per machine)
python --version

# 2. Create a private package box (once per project)
python -m venv .venv

# 3. Enter the box (every new terminal)
.venv\Scripts\Activate.ps1

# 4. Install the exact versions from requirements.txt
python -m pip install -r requirements.txt

# 5. Create the project and the app (once)
django-admin startproject config .
python manage.py startapp store""",
        [
            "`--version` proves Python is installed and on PATH.",
            "`venv` isolates this project's packages from every other project.",
            "Activation makes `python` and `pip` point inside `.venv`.",
            "`-r requirements.txt` installs Django, Pillow, psycopg and dotenv.",
            "`startproject config .` creates `config/` and `manage.py` here.",
            "`startapp store` creates the app files we will fill in.",
        ],
        why="The order is strict: create the venv, activate it, install packages, "
            "then start the project. Skipping a step breaks the next one.",
        mistake="Installing Django globally, then wondering why the project "
                "cannot see it. Check for the `(.venv)` prompt first.",
        lang="bash",
        note="Make interns read the prompt aloud before every command. The "
             "`(.venv)` prefix is the proof they are in the right box. Ask: "
             "which of these commands runs only once per machine, once per "
             "project, and every terminal? Answers: version, venv, activate.",
    )

    code_slide(
        prs, "12", "Database commands: start, check, stop",
        "PowerShell",
        r"""# First time only: cluster + role + database + .env
powershell -File scripts\setup_postgres.ps1

# Every session: start the server on 127.0.0.1:5433
powershell -File scripts\start_postgres.ps1

# Check the door: "accepting connections" means ready
& "C:\Program Files\PostgreSQL\19\bin\pg_isready.exe" `
  -h 127.0.0.1 -p 5433

# End of day: stop it cleanly
powershell -File scripts\stop_postgres.ps1""",
        [
            "`setup` creates `.pgdata`, `verdia_db`, `verdia_user` and `.env`.",
            "`start` boots the database process; run it after every reboot.",
            "`pg_isready` tests the TCP port; it changes nothing.",
            "`stop` shuts the server down safely at the end of the day.",
        ],
        why="Django is not the database. PostgreSQL must be running before "
            "`migrate` or `runserver`, or Django cannot connect.",
        mistake="Starting Django first. The error is `connection refused` on "
                "port 5433, not a Python error.",
        lang="bash",
        note="Run setup once, then start/stop every session. The scripts find "
             "the installed PostgreSQL bin folder, so interns do not need psql "
             "on PATH. Open the SQL shell only when needed: run psql from the "
             "same bin folder with -U verdia_user -p 5433 -d verdia_db.",
    )

    code_slide(
        prs, "12", "Migration commands: recipe vs cooking",
        "PowerShell",
        r"""# 1. Models changed? Write the recipe files.
python manage.py makemigrations

# 2. Read the SQL before applying it (optional).
python manage.py sqlmigrate store 0001

# 3. Apply every pending recipe to PostgreSQL.
python manage.py migrate

# 4. See what is applied and what is pending.
python manage.py showmigrations

# 5. Empty the data but keep the tables (careful).
python manage.py flush --noinput""",
        [
            "`makemigrations` compares models with migration files and writes "
            "a new `0002_...py` file. It does not touch the database.",
            "`sqlmigrate` prints the SQL for one migration. It changes nothing.",
            "`migrate` runs pending files in order: CREATE and ALTER tables.",
            "`showmigrations` marks applied files with `[X]` and pending with `[ ]`.",
            "`flush` deletes every row but keeps the schema. Re-seed afterwards.",
        ],
        why="PostgreSQL cannot read Python classes. Migrations translate models "
            "into SQL and remember which changes already ran.",
        mistake="Running `migrate` without `makemigrations` after a model edit. "
                "No new migration exists, so the table does not change.",
        lang="bash",
        note="Use the recipe analogy: makemigrations writes the recipe, migrate "
             "cooks it. `sqlmigrate` lets you read the recipe before cooking. "
             "Ask: which command changes the database? Only migrate and flush. "
             "The others are read-only or file-writing.",
    )

    code_slide(
        prs, "12", "Daily commands: run, check, explore, prove, seed",
        "PowerShell",
        r"""# Start the development server (auto-reloads on save)
python manage.py runserver

# Validate the project without starting a server
python manage.py check

# Open a Python shell with Django settings loaded
python manage.py shell

# Run all automated tests on a separate test database
python manage.py test

# Load demo categories, products and users (idempotent)
python manage.py seed_products""",
        [
            "`runserver` serves the site on port 8000; Ctrl+C stops it.",
            "`check` is the fast syntax and configuration check.",
            "`shell` lets you query models interactively; type `exit()`.",
            "`test` creates `test_verdia_db`, runs 7 tests, then destroys it.",
            "`seed_products` loads repeatable demo data after a reset.",
        ],
        why="Five commands answer five different questions: run it, validate it, "
            "explore it, prove it, populate it. Using the wrong one wastes time.",
        mistake="Using `runserver` as a syntax checker. `check` is faster and "
                "does not hold port 8000.",
        lang="bash",
        note="Ask interns to name the command for each situation: the site is "
             "not starting, a page is missing data, a change broke checkout, "
             "the database is empty. Answers: check, shell, test, seed. This "
             "turns a list of commands into a decision tree.",
    )

    cards_slide(
        prs, "12", "The exact order: first run, every session, after a change",
        [
            ("FIRST RUN", "Once per machine",
             "1. python -m venv .venv\n"
             "2. Activate .venv\n"
             "3. pip install -r requirements.txt\n"
             "4. scripts\\setup_postgres.ps1\n"
             "5. python manage.py migrate\n"
             "6. python manage.py seed_products\n"
             "7. python manage.py runserver"),
            ("EVERY SESSION", "After a reboot",
             "1. Open the project root\n"
             "2. Activate .venv\n"
             "3. scripts\\start_postgres.ps1\n"
             "4. python manage.py runserver\n"
             "5. Ctrl+C stops Django\n"
             "6. scripts\\stop_postgres.ps1"),
            ("AFTER A CHANGE", "Models or packages",
             "1. Edit models.py\n"
             "2. python manage.py makemigrations\n"
             "3. python manage.py migrate\n"
             "4. Update admin / view / template\n"
             "5. python manage.py test\n"
             "6. python manage.py runserver"),
        ],
        subtitle="The commands do not change. The moment decides the order.",
        cols=3,
        note="Print this slide. Interns should tape it above their desk for the "
             "first week. The most common mistake is mixing first-run commands "
             "with every-session commands: they run setup again, or forget to "
             "start PostgreSQL before runserver.",
    )

    table_slide(
        prs, "12", "What success looks like",
        ["Command", "Success signal", "If it fails"],
        [
            ["python --version", "Python 3.12 or newer", "Install Python; tick Add to PATH"],
            [".venv\\Scripts\\Activate.ps1", "Prompt starts with (.venv)", "Set-ExecutionPolicy RemoteSigned"],
            ["pip install -r requirements.txt", "Successfully installed ...", "Activate the venv first"],
            ["scripts\\start_postgres.ps1", "accepting connections", "Check PostgreSQL is installed"],
            ["python manage.py migrate", "Applying ... OK", "Start PostgreSQL; check .env"],
            ["python manage.py seed_products", "Seed data created", "Run migrate first"],
            ["python manage.py runserver", "Starting development server", "Free port 8000 or use 8001"],
            ["python manage.py test", "Ran 7 tests ... OK", "Read the last traceback line"],
        ],
        widths=[4.5, 3.8, 3.7],
        subtitle="Success has a shape. If you do not see it, stop and fix that step.",
        size=10.5,
        mono_cols=(0,),
        note="Do not let interns continue on a red error. The success signal is "
             "the checkpoint: version number, (.venv), accepting connections, "
             "Applying OK, Seed data created, Starting server, 7 tests OK. Ask "
             "them to paste the signal, not just say 'it worked'.",
    )


# ---------------------------------------------------------------------------
# Module 13 - Build order
# ---------------------------------------------------------------------------
def module_13(prs):
    section(prs, "13", "Build order",
            "The exact sequence for writing the files: what comes first, why "
            "each layer depends on the one before it, and what every block of "
            "code is for.",
            "Reference", "13")

    s = new(prs)
    y = header(s, "13", "The golden rule: write in dependency order",
               "Data first, page last. Each layer uses names from the layer before it.")
    flow(s, [
        ("MODEL", "Describe the data"),
        ("MIGRATE", "Create the tables"),
        ("ADMIN", "Check the data"),
        ("URL", "Choose the address"),
        ("VIEW", "Fetch and decide"),
        ("TEMPLATE", "Render HTML"),
        ("TEST", "Prove the flow"),
    ], y + 0.28, height=1.35)
    callout(s, 0.65, y + 1.92, 12.03, 0.92, "Why this order works",
            "A template cannot guess context keys. A view cannot query a table "
            "that models have not described. A URL cannot point at a view that "
            "does not exist.", tone="sage")
    bullets(s, 0.72, y + 3.05, 11.9, 2.1, [
        "Data first: models and migrations define every name the rest of the app uses.",
        "Request next: URLs and views turn an address into a Python response.",
        "Page after that: templates only display what the view passes in.",
        "Test last: the test proves the whole chain still works after a change.",
    ], size=14, gap=6)
    footer(s, "13", len(prs.slides))
    notes(s, "This is the slide to return to whenever an intern is stuck. Ask: "
             "which layer are you editing, and does the layer below it exist? "
             "If the template shows nothing, check the context. If the view "
             "cannot find data, check the model and migration. If the URL 404s, "
             "check the pattern and name.")

    cards_slide(
        prs, "13", "Build order at a glance",
        [
            ("DATA LAYER", "Tables and rules",
             "1. settings.py\n"
             "   wire app, DB, templates\n"
             "2. models.py\n"
             "   5 tables and rules\n"
             "3. makemigrations + migrate\n"
             "   create the tables\n"
             "4. admin.py\n"
             "   owner screens"),
            ("REQUEST LAYER", "Address to response",
             "5. config/urls.py\n"
             "   root dispatcher\n"
             "6. store/urls.py\n"
             "   page addresses\n"
             "7. views.py\n"
             "   query and decide\n"
             "8. templates/\n"
             "   base + page HTML"),
            ("QUALITY LAYER", "Input, data, proof",
             "9. forms.py\n"
             "   validate input\n"
             "10. context_processors.py\n"
             "    shared template data\n"
             "11. seed_products.py\n"
             "    repeatable demo data\n"
             "12. tests.py\n"
             "    prove the flow\n"
             "13. static/css\n"
             "    make it feel finished"),
        ],
        subtitle="Tick each line only when the previous line runs without an error.",
        cols=3,
        note="This is the map for the whole project. Interns should write it in "
             "their notebook. The numbers matter: if they jump from models to "
             "templates, they will invent context keys that the view never "
             "sends. If they jump from models to views, the table may not exist "
             "yet because migrate was skipped.",
    )

    code_slide(
        prs, "13", "Step 1 - settings.py: connect the pieces",
        "config/settings.py",
        r"""INSTALLED_APPS = [
    ...
    "store",                              # 1 turn the app on
]

TEMPLATES = [{
    "DIRS": [BASE_DIR / "templates"],     # 2 HTML folder
    ...
}]

DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql",   # 3 database
    "NAME": os.environ.get("DB_NAME", "verdia_db"),
    ...
}}

STATIC_URL = "static/"                   # 4 our CSS
MEDIA_URL = "media/"                     # 5 user uploads
LOGIN_URL = "login"                      # 6 auth redirect
SHIPPING_FEE = 49                        # 7 money rule
FREE_SHIPPING_ABOVE = 999""",
        [
            "`INSTALLED_APPS` registers `store` so models, admin and templates load.",
            "`DIRS` tells `render()` where the HTML files live.",
            "`DATABASES` points Django at PostgreSQL; `.env` supplies secrets.",
            "`STATIC` and `MEDIA` separate files we write from files users upload.",
            "`LOGIN_URL` sends guests to `/login/` when a view is protected.",
            "Money rules stay here, so cart, checkout and footer agree.",
        ],
        why="Every later file assumes the app is on, the templates are findable "
            "and the database is reachable. This is the foundation.",
        mistake="Writing views before adding `store` to INSTALLED_APPS. The app "
                "exists on disk but Django does not load it.",
        note="Do not read the file line by line. Point at the seven jobs: apps, "
             "templates, database, static, media, auth, money. Ask: which block "
             "would you change to move the database to another server? Only "
             "DATABASES. Which block changes the free-shipping limit? Only "
             "settings. That is the point of a single source of truth.",
    )

    code_slide(
        prs, "13", "Step 2 - models.py: describe the five tables",
        "store/models.py",
        r"""class Category(models.Model):              # 1 groups
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True)

class Product(models.Model):               # 2 catalogue
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

class CartItem(models.Model):              # 3 cart line
    user = models.ForeignKey(settings.AUTH_USER_MODEL,
                             on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

class Order(models.Model):                 # 4 placed order
    user = models.ForeignKey(settings.AUTH_USER_MODEL,
                             on_delete=models.CASCADE)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)

class OrderItem(models.Model):             # 5 frozen line
    order = models.ForeignKey(Order, related_name="items",
                              on_delete=models.CASCADE)
    product_name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)""",
        [
            "Category: groups products; `slug` is the URL key.",
            "Product: FK to Category; `DecimalField` for money; `is_active` hides.",
            "CartItem: one row per user + product; a unique constraint stops duplicates.",
            "Order: address and totals copied at checkout; `status` is a choice.",
            "OrderItem: copies product name and price so old orders never change.",
        ],
        why="Pages can only use fields that exist. Write and migrate the data "
            "before views and templates, or you will invent names that fail.",
        mistake="Using `FloatField` for money, or deleting a category that still "
                "has products. `PROTECT` stops the delete on purpose.",
        note="Five tables, five jobs. Ask: why is price a Decimal and not a "
             "Float? Money must be exact. Why copy product_name into OrderItem? "
             "Because the product may be renamed or deleted later, but the "
             "customer's receipt must not change. This is the snapshot idea.",
    )

    code_slide(
        prs, "13", "Inside one model: the ten parts",
        "store/models.py - Product",
        r"""class Product(models.Model):                    # 1 table
    category = models.ForeignKey(                # 2 relationship
        Category, related_name="products",
        on_delete=models.PROTECT)
    name = models.CharField(max_length=200)      # 3 text column
    price = models.DecimalField(                 # 4 money
        max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)  # 5 soft delete

    class Meta:                                  # 6 table options
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):             # 7 slug rule
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def in_stock(self):                          # 8 computed
        return self.stock > 0

    def get_absolute_url(self):                  # 9 page link
        return reverse("product_detail", args=[self.slug])

    def __str__(self):                           # 10 admin label
        return self.name""",
        [
            "1-2: class = table; ForeignKey = relationship to another table.",
            "3-5: fields become columns. `Decimal` for money, boolean for hiding.",
            "6: `Meta` sets default ordering and table-level options.",
            "7: `save()` fills the slug once, before every insert or update.",
            "8: `@property` computes in Python; it is not a database column.",
            "9-10: `get_absolute_url()` gives one canonical link; `__str__` labels admin rows.",
        ],
        why="A model is not just a table. It carries the rules and helpers that "
            "views and templates reuse, so the rule lives in one place.",
        mistake="Writing slug generation in every view, or putting business "
                "logic in the template. Put it on the model or in the view.",
        note="Read the ten numbered comments aloud. This is the anatomy lesson "
             "for every model in the project. Ask interns to open Category and "
             "find the same parts: fields, Meta, save, get_absolute_url, "
             "__str__. Repetition is the point.",
    )

    code_slide(
        prs, "13", "Step 3 - migrations: the bridge to PostgreSQL",
        "store/migrations/0001_initial.py",
        r"""# Generated by makemigrations. Do not hand-write the first one.
operations = [
    migrations.CreateModel(
        name="Product",
        fields=[
            ("id", models.BigAutoField(primary_key=True)),
            ("name", models.CharField(max_length=200)),
            ("price", models.DecimalField(
                max_digits=10, decimal_places=2)),
            ("stock", models.PositiveIntegerField(default=0)),
        ],
    ),
]

# migrate records the filename in the django_migrations table.""",
        [
            "Each `CreateModel` becomes a `CREATE TABLE` statement.",
            "Each field becomes a column with a database type.",
            "`dependencies` decide the order between migration files.",
            "`makemigrations` writes the file; `migrate` runs it.",
            "Never edit an old migration after it has run on shared data.",
        ],
        why="The database is older than your code. Migrations keep the two in "
            "sync without deleting data or rebuilding by hand.",
        mistake="Deleting migration files to 'start clean'. You lose the schema "
                "history and create drift between machines.",
        note="Show the generated file, then run `python manage.py sqlmigrate "
             "store 0001` live. The SQL is the proof that Python classes became "
             "real tables. Emphasise: migration files are code, keep them in "
             "version control, and never edit them after they have run.",
    )

    code_slide(
        prs, "13", "Step 4 - admin.py: the owner's screens",
        "store/admin.py",
        r"""@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "stock")
    list_filter = ("category", "is_active")
    list_editable = ("price", "stock", "is_active")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = ("product_name", "price", "quantity")""",
        [
            "`@admin.register` attaches the model to the admin site.",
            "`list_display` chooses the columns on the list page.",
            "`list_filter` adds the sidebar filters.",
            "`list_editable` lets the owner edit without opening each row.",
            "`search_fields` powers the search box.",
            "`prepopulated_fields` fills the slug from the name.",
            "`OrderItemInline` shows order lines inside the order page.",
        ],
        why="After models, before views: the owner needs a screen to add the "
            "first product. The admin gives that screen for almost no code.",
        mistake="Forgetting to register a model. It exists in the database but "
                "never appears in `/admin/`.",
        note="Open the admin and show the product list, the filters and the "
             "order inline. Ask: which line makes the price editable in the "
             "list? list_editable. Which line stops staff from deleting an "
             "order line? can_delete=False. Connect every line to a screen.",
    )

    code_slide(
        prs, "13", "Step 5 - URLs: give each page an address",
        "config/urls.py + store/urls.py",
        r"""# config/urls.py - the root dispatcher
urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("store.urls")),
]

# store/urls.py - the shop's pages
urlpatterns = [
    path("", views.home, name="home"),
    path("shop/", views.product_list, name="product_list"),
    path("product/<slug:slug>/", views.product_detail,
         name="product_detail"),
    path("cart/", views.cart_view, name="cart"),
]""",
        [
            "`path(route, view, name)` is the whole pattern.",
            "Route is what the browser types; `<slug:slug>` captures a value.",
            "View is the function Django calls with `request` and the captured value.",
            "Name is the stable handle used by `{% url %}` and `reverse()`.",
            "The root file delegates the shop to `store.urls`.",
        ],
        why="A URL is the contract between the browser and Python. Write the "
            "map before the destination so every name is fixed.",
        mistake="Changing a URL name but not every template that uses it. The "
                "result is `NoReverseMatch`.",
        note="Trace two URLs aloud: `/` and `/product/wireless-headphones/`. "
             "Point at the empty string, the include, the slug converter and the "
             "name. Ask: which file would you edit to add `/about/`? config "
             "urls if it is site-wide, store urls if it belongs to the shop.",
    )

    code_slide(
        prs, "13", "Step 6 - views.py: read a read-only view in order",
        "store/views.py - product_list",
        r"""def product_list(request, category_slug=None):
    products = Product.objects.filter(is_active=True)   # 1 query
    category = None
    if category_slug:                                  # 2 filter
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    query = request.GET.get("q", "").strip()            # 3 search
    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query))

    paginator = Paginator(products, 9)                  # 4 paginate
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "store/product_list.html", { # 5 context
        "products": page,
        "category": category,
        "query": query,
    })""",
        [
            "`request` is always the first argument.",
            "A QuerySet starts with `Model.objects` and stays lazy.",
            "`get_object_or_404` turns a missing row into a 404 response.",
            "Filters run in PostgreSQL; do not load everything then filter in Python.",
            "`Paginator` keeps the page small and fast.",
            "`render` combines the template with the context dictionary.",
        ],
        why="Read-only views are the easiest place to learn the pattern: "
            "request → query → filter → context → HTML.",
        mistake="Loading all products and filtering in Python. The database is "
                "faster and already built for it.",
        note="Follow the five numbered blocks on the slide. Then ask interns to "
             "predict what the template receives: products, category, query. "
             "If they can name the context keys, they understand the view. "
             "Change the paginator number live and show the page count change.",
    )

    code_slide(
        prs, "13", "Inside a write view: checkout in order",
        "store/views.py - checkout",
        r"""@login_required
def checkout(request):
    items = CartItem.objects.filter(user=request.user)  # 1 cart
    if not items.exists():                              # 2 guard
        messages.warning(request, "Your cart is empty.")
        return redirect("cart")

    form = CheckoutForm(request.POST or None)           # 3 form
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():                       # 4 all-or-nothing
            order = Order.objects.create(...)            # 5 order
            for item in items:                           # 6 snapshot
                OrderItem.objects.create(...)
                item.product.stock -= item.quantity
                item.product.save()
            items.delete()                               # 7 clear cart
        return redirect("order_success", order.order_number)
    return render(request, "store/checkout.html", {"form": form})""",
        [
            "`@login_required` blocks guests before any query runs.",
            "The empty-cart guard prevents a zero-line order.",
            "The form validates before any database write.",
            "`transaction.atomic()` commits everything or rolls everything back.",
            "The order is created, then each line is snapshotted.",
            "Stock drops and the cart is cleared inside the same transaction.",
            "Redirect after POST stops a refresh from placing a duplicate order.",
        ],
        why="A write view has one job: change several tables safely, then leave. "
            "Atomic is what makes 'several tables' safe.",
        mistake="Writing the order before validating the form, or skipping "
                "atomic and leaving half an order when one line fails.",
        note="This is the most important view in the shop. Walk the failure "
             "cases: empty cart, invalid form, out-of-stock product, database "
             "error mid-loop. Ask: what would happen without atomic? A partial "
             "order and reduced stock with no completed order. That is the "
             "lesson.",
    )

    code_slide(
        prs, "13", "Step 7 - templates: HTML with holes",
        "templates/base.html + product_list.html",
        r"""<!-- templates/base.html -->
{% load static %}
<link rel="stylesheet" href="{% static 'css/style.css' %}">
{% block content %}{% endblock %}

<!-- templates/store/product_list.html -->
{% extends "base.html" %}
{% block content %}
  {% for product in products %}
    <a href="{% url 'product_detail' product.slug %}">
      {{ product.name }} - Rs. {{ product.price }}
    </a>
  {% empty %}
    <p>No products yet.</p>
  {% endfor %}
{% endblock %}""",
        [
            "`{% extends %}` reuses the shared shell: navbar, messages, footer.",
            "`{% block %}` is the hole each page fills.",
            "`{% for %}` loops over the context list the view passed.",
            "`{% empty %}` handles the zero-results case without a crash.",
            "`{% url %}` builds links from names, not hardcoded paths.",
            "`{% csrf_token %}` is required inside every POST form.",
        ],
        why="Templates come after views because the context keys decide the "
            "variable names. The view is the contract; the template displays it.",
        mistake="Hardcoding `/product/.../` and forgetting `{% csrf_token %}`. "
                "Both break when routes or security change.",
        note="Show the same page with one product and with zero products. The "
             "`{% empty %}` block is the difference between a polished shop and "
             "a blank page. Ask: where does `products` come from? The view's "
             "context dictionary. If the name changes, the template breaks.",
    )

    code_slide(
        prs, "13", "Step 8 - forms.py: validate before saving",
        "store/forms.py",
        r"""class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email")

class CheckoutForm(forms.Form):
    full_name = forms.CharField(max_length=120)
    email = forms.EmailField()
    phone = forms.CharField(max_length=20)
    address = forms.CharField(widget=forms.Textarea)""",
        [
            "`UserCreationForm` gives password hashing and password rules free.",
            "`forms.Form` is for data not tied to one model, like an address.",
            "Each field defines an input and its validation rules.",
            "`is_valid()` checks every field before the view writes anything.",
            "`cleaned_data` is the safe, typed result after validation.",
            "`save()` persists only after the form passes.",
        ],
        why="Never trust the browser. A user can POST any value, skip fields or "
            "send a negative quantity. Forms are the gate.",
        mistake="Saving `request.POST` directly. Invalid or malicious data "
                "reaches the database.",
        note="Show what happens when the form is submitted empty: field errors, "
             "no database write. Then show a valid submit. Ask: why is the "
             "email field in RegisterForm when User already has an email? "
             "Because the default UserCreationForm does not require it; we do.",
    )

    code_slide(
        prs, "13", "Step 9 - context_processors.py: data on every page",
        "store/context_processors.py",
        r"""def store_extras(request):
    cart_count = 0
    if request.user.is_authenticated:
        cart_count = (
            CartItem.objects
            .filter(user=request.user)
            .aggregate(total=Sum("quantity"))["total"] or 0
        )

    return {
        "cart_count": cart_count,
        "nav_categories": Category.objects.all(),
        "SHIPPING_FEE": settings.SHIPPING_FEE,
        "FREE_SHIPPING_ABOVE": settings.FREE_SHIPPING_ABOVE,
    }""",
        [
            "The function runs for every template render.",
            "`cart_count` powers the navbar badge.",
            "`nav_categories` builds the category menu on every page.",
            "The shop rules are exposed to templates without repeating views.",
            "Keep it small: every query here runs on every page.",
        ],
        why="Base.html needs the same data everywhere. A context processor "
            "avoids copying the same three lines into sixteen views.",
        mistake="Loading every product here. The navbar only needs categories "
                "and a cart count; heavy queries slow the whole site.",
        note="Open base.html and point at the cart badge and category menu. Ask: "
             "where do those names come from? The context processor. Then ask: "
             "if we add a wishlist count, where does it go? Here, once, and every "
             "template can use it. Warn about doing too much here.",
    )

    code_slide(
        prs, "13", "Step 10 - seed_products: repeatable demo data",
        "store/management/commands/seed_products.py",
        r"""class Command(BaseCommand):
    help = "Create demo categories, products and users."

    def handle(self, *args, **options):
        for name in ["Electronics", "Fashion"]:
            Category.objects.update_or_create(
                name=name,
                defaults={"slug": slugify(name)},
            )

        Product.objects.update_or_create(
            slug="wireless-headphones",
            defaults={"name": "Wireless Headphones", ...},
        )

        self.stdout.write(self.style.SUCCESS("Seed data created."))""",
        [
            "The path matters: `store/management/commands/seed_products.py`.",
            "`BaseCommand` + `handle()` is the contract Django calls.",
            "`update_or_create` makes the command idempotent: safe to rerun.",
            "`self.stdout.write` gives the terminal a clear success line.",
            "Why: demo data in one command, repeatable after flush or reset.",
        ],
        why="Typing categories and products by hand is slow and inconsistent. "
            "A command makes the demo reproducible on every laptop.",
        mistake="Using `create()` instead of `update_or_create()`. The second "
                "run crashes on a unique field.",
        note="Run the command twice in front of the class. The second run should "
             "not duplicate anything. That is idempotence. Ask: why is this a "
             "management command and not a view? Because it is an operator task, "
             "not a browser request. It belongs in the terminal.",
    )

    code_slide(
        prs, "13", "Step 11 - tests.py: prove the flow",
        "store/tests.py",
        r"""class ShopFlowTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Test")
        self.product = Product.objects.create(
            category=self.category, name="Test Product",
            price=Decimal("1000.00"), stock=10)
        self.user = User.objects.create_user(
            username="customer", password="TestPass@123")

    def test_full_checkout_flow(self):
        self.client.login(username="customer", password="TestPass@123")
        self.client.post(reverse("add_to_cart",
                                 args=[self.product.id]),
                         {"quantity": 2})
        self.client.post(reverse("checkout"), {...})
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(OrderItem.objects.get().quantity, 2)
        self.assertEqual(self.product.stock, 8)""",
        [
            "`setUp()` runs before every test: fresh, known data.",
            "`self.client` is a fake browser that talks to your views.",
            "`reverse(\"name\")` builds URLs from names, not hardcoded paths.",
            "Assertions check both the response and the database result.",
            "Django creates a separate test database and destroys it afterwards.",
            "Run the suite after every change; it is the safety net.",
        ],
        why="Tests come last because they lock in behaviour that already works. "
            "The next change cannot silently break checkout.",
        mistake="Asserting only the status code. A 200 page can still have the "
                "wrong order total or unchanged stock.",
        note="Run the test suite live and show the seven dots. Then break one "
             "assertion on purpose and show the failure message. Ask: why does "
             "the test database disappear? Because it is disposable; your real "
             "verdia_db is never touched. Tests are proof, not extra work.",
    )
