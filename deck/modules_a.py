"""Modules 0-3: setup, mental model, project anatomy, settings."""
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from theme import (
    AMBER, AMBER_BG, BLUE, BLUE_BG, CODE_BG, GREEN, GREEN_BG, INK, LINE,
    MUTED, PAPER, RED, RED_BG, SAGE, SAND, WHITE, arrow, bullets, callout,
    bullets_slide, card, cards_slide, code_box, code_slide, cover, flow,
    footer, full_code_slide, header, new, notes, rect, section, slide_bg,
    screenshot_slide, stat_row, table_slide, text, two_col_cards,
)


# ---------------------------------------------------------------------------
# Module 0 - Setup
# ---------------------------------------------------------------------------
def module_0(prs):
    section(prs, "00", "Setup and first run",
            "Install Python, create a virtual environment, start the Django "
            "project and see your first page in the browser.", "Day 1", "00")

    cards_slide(
        prs, "00", "What is a web app, really?",
        [
            ("Client", "Browser",
             "Chrome asks for a URL, renders HTML and sends form data back. "
             "It knows nothing about your database."),
            ("Server", "Django",
             "Receives the request, runs Python, asks the database for data, "
             "and returns a finished HTML page."),
            ("Storage", "PostgreSQL",
             "A real database server on port 5433. It stores products, carts "
             "and orders. Django connects over TCP."),
        ],
        subtitle="Three moving parts. Every feature in this course touches all three.",
        note="Start with the big picture. The browser is the customer's window. "
             "Django is the shop assistant who fetches things. PostgreSQL is the "
             "stockroom. Ask: when you click Add to cart, which of the three "
             "parts changes? Answer: all three - the request goes to Django, "
             "the cart row is saved in PostgreSQL, and the browser gets new HTML.",
    )

    code_slide(
        prs, "00", "Step 1 - Install Python and check it",
        "PowerShell",
        "python --version\n"
        "# Python 3.13.x\n\n"
        "py --version\n"
        "# also works on Windows\n\n"
        "python -m pip --version\n"
        "# pip ships with Python",
        [
            "Install Python 3.12 or newer from python.org.",
            "Tick “Add Python to PATH” during installation.",
            "Open a NEW PowerShell after installing.",
            "One command should print a version, not an error.",
        ],
        why="Django is a Python library. If `python` is not found, nothing else "
            "in this course will work.",
        mistake="Typing `python3` on Windows. Use `python` or `py`.",
        lang="bash",
        note="Do this together, slowly. Ask every intern to paste the output in "
             "the chat. If `python` opens the Microsoft Store, Python was not "
             "installed from python.org or PATH was not ticked. Fix that first.",
    )

    code_slide(
        prs, "00", "Step 2 - Create and activate a virtual environment",
        "PowerShell",
        "mkdir verdia-single-vendor\n"
        "cd verdia-single-vendor\n\n"
        "python -m venv .venv\n"
        ".venv\\Scripts\\Activate.ps1\n\n"
        "# Your prompt now starts with (.venv)\n"
        "python -m pip install --upgrade pip",
        [
            "A venv is a private box of packages for this project.",
            "Two projects can use different Django versions.",
            "Activate it every time you open a new terminal.",
            "The (.venv) prefix proves it is active.",
        ],
        why="Without a venv, every project shares the same packages and one "
            "upgrade can break another project.",
        mistake="If PowerShell blocks the activate script, run: Set-ExecutionPolicy "
                "-Scope CurrentUser RemoteSigned, then try again.",
        lang="bash",
        note="Explain the venv with a toolbox analogy: each project gets its own "
             "toolbox. The (.venv) prefix is the label on the box. Ask interns to "
             "close the terminal, reopen it, and notice the prompt loses the "
             "prefix until they activate again.",
    )

    code_slide(
        prs, "00", "Step 3 - Install Django, Pillow and psycopg",
        "PowerShell",
        "python -m pip install django Pillow \"psycopg[binary]\" python-dotenv\n\n"
        "python -m django --version\n"
        "# 6.0.x\n\n"
        "python -c \"import psycopg; print(psycopg.__version__)\"\n"
        "# 3.x\n\n"
        "python -m pip freeze > requirements.txt",
        [
            "Django builds the website.",
            "Pillow handles uploaded product images.",
            "psycopg is the PostgreSQL driver.",
            "python-dotenv loads credentials from .env.",
        ],
        why="Django talks to PostgreSQL through psycopg. dotenv keeps database "
            "passwords out of settings.py.",
        mistake="Installing without activating the venv. The packages land in the "
                "global Python and the project cannot see them.",
        lang="bash",
        note="Show `pip list` before and after. `psycopg[binary]` installs a "
             "prebuilt driver, so no C compiler is needed on Windows. Point out "
             "that requirements.txt is a plain text list of packages, not magic.",
    )

    code_slide(
        prs, "00", "Step 4 - Create the project and the app",
        "PowerShell",
        "django-admin startproject config .\n"
        "# If django-admin is not found:\n"
        "python -m django startproject config .\n\n"
        "python manage.py startapp store\n\n"
        "# Result:\n"
        "# manage.py  config/  store/",
        [
            "`config` is the project: settings and root URLs.",
            "`store` is the app: all shop logic.",
            "The dot means “create here”, not a nested folder.",
            "One project can hold many apps.",
        ],
        why="Django separates site-wide configuration (project) from feature "
            "code (app). This project has exactly one app.",
        mistake="Forgetting the dot and getting config/config/manage.py. Delete "
                "the nested folder and run the command again.",
        lang="bash",
        note="Run `dir` after each command. Interns should see manage.py in the "
             "current folder. Explain that `startapp store` created a folder with "
             "models.py, views.py, admin.py and tests.py - files we will fill in "
             "one by one.",
    )

    code_slide(
        prs, "00", "Step 5 - Set up PostgreSQL",
        "PowerShell",
        "powershell -ExecutionPolicy Bypass `\n"
        "  -File scripts\\setup_postgres.ps1\n\n"
        "# Later sessions: start the server\n"
        "powershell -ExecutionPolicy Bypass `\n"
        "  -File scripts\\start_postgres.ps1\n\n"
        "# Stop it when finished\n"
        "powershell -ExecutionPolicy Bypass `\n"
        "  -File scripts\\stop_postgres.ps1",
        [
            "Install PostgreSQL 16 or newer first.",
            "The script creates a private cluster in .pgdata/.",
            "It uses port 5433, so it cannot clash with 5432.",
            "It creates verdia_db, verdia_user and .env.",
        ],
        why="Django needs a running database server before migrate. A private "
            "cluster keeps the class isolated from any other PostgreSQL install.",
        mistake="Forgetting to start the server after a reboot. Django then fails "
                "with `connection refused` on port 5433.",
        lang="bash",
        note="Run the setup script together. Then show .env and explain that "
             "passwords live there, not in settings.py. Ask: why port 5433? "
             "Because the machine may already run PostgreSQL on 5432. The "
             "scripts discover the installed bin folder automatically.",
    )

    screenshot_slide(
        prs, "00", "Step 6 - Run the server",
        "http://127.0.0.1:8000/",
        "The Django rocket page means the project is alive.",
        [
            "Run: python manage.py runserver",
            "Open the URL in the browser.",
            "Stop the server with Ctrl+C.",
            "127.0.0.1 means “this computer”.",
            "The server reloads when you save Python files.",
            "Never edit files while a command is still typing.",
        ],
        note="This is the first dopamine hit. Let them see the rocket. Explain "
             "that 8000 is the port - the door number on their computer. If the "
             "port is busy, Django suggests another one. Ctrl+C stops the server; "
             "if they close the terminal, the server stops too.",
    )

    table_slide(
        prs, "00", "Setup errors and how to fix them",
        ["Symptom", "Usual cause", "Fix"],
        [
            ["`python` is not recognized", "Python not on PATH",
             "Reinstall and tick Add to PATH"],
            ["`django-admin` is not recognized", "Scripts folder not on PATH",
             "Use `python -m django ...`"],
            ["Activate.ps1 cannot be loaded", "PowerShell policy",
             "Set-ExecutionPolicy RemoteSigned"],
            ["Port 8000 already in use", "Another server is running",
             "Stop it or use port 8001"],
            ["No module named django", "venv not active",
             "Activate .venv and reinstall"],
        ],
        widths=[3.4, 3.2, 4.0],
        subtitle="Keep this slide open during the first lab.",
        note="Do not let interns spend an hour on setup. Most problems are PATH, "
             "venv activation, or the wrong folder. Ask them to run `pwd` and "
             "`python --version` and paste both. That solves half the tickets.",
    )


# ---------------------------------------------------------------------------
# Module 1 - How Django thinks
# ---------------------------------------------------------------------------
def module_1(prs):
    section(prs, "01", "How Django thinks",
            "The request/response cycle, MVT, and the five files you will edit "
            "every single day.", "Day 2", "01")

    # Request/response diagram
    s = new(prs)
    y = header(s, "01", "Follow one click through Django",
               "A browser never talks to the database directly. Django does.")
    flow(s, [
        ("Browser", "GET /product/yoga-mat/"),
        ("URL dispatcher", "config/urls.py → store/urls.py"),
        ("View", "store/views.py → product_detail()"),
        ("Model", "Product.objects.get(slug=...)"),
        ("Template", "templates/store/product_detail.html"),
    ], y + 0.35, height=1.45)
    callout(s, 0.65, y + 2.35, 12.03, 0.95,
            "The return trip",
            "The template is filled with data, rendered to HTML, and sent back "
            "with HTTP 200. If the product is missing, the view returns 404.",
            tone="sage")
    stat_row(s, y + 3.55, [
        ("1", "request in"),
        ("3", "layers of Python"),
        ("1", "HTML page out"),
    ])
    footer(s, "01", len(prs.slides))
    notes(s, "Walk the arrows one by one. The URL dispatcher is a switchboard, "
             "not a file server. The view is the only place that decides what "
             "happens. The model is the database translator. The template is "
             "HTML with holes. Ask: where would you add a new page called "
             "/about/? Answer: a URL pattern plus a view plus a template.")

    # MVT diagram
    s = new(prs)
    y = header(s, "01", "MVT: the three jobs",
               "Model = data. View = decisions. Template = presentation.")
    boxes = [
        (0.75, 2.0, "MODEL", "models.py", "Tables, fields, rules.\nTalks to PostgreSQL.",
         GREEN, GREEN_BG),
        (4.95, 1.25, "VIEW", "views.py", "Receives the request.\nFetches and prepares data.",
         BLUE, BLUE_BG),
        (9.15, 2.0, "TEMPLATE", "templates/", "HTML with {{ variables }}\nand {% tags %}.",
         AMBER, AMBER_BG),
    ]
    for x, by, label, path, body, accent, fill in boxes:
        rect(s, x, by, 3.35, 2.3, fill=fill, line=LINE, radius=0.08)
        text(s, x + 0.25, by + 0.22, 2.85, 0.24, label, size=10, color=accent,
             bold=True)
        text(s, x + 0.25, by + 0.52, 2.85, 0.34, path, size=16, color=INK,
             bold=True)
        text(s, x + 0.25, by + 1.02, 2.85, 0.95, body, size=11.5, color=MUTED,
             spacing=1.15)
    arrow(s, 3.95, 3.15, 4.95, 2.70)
    arrow(s, 8.30, 2.70, 9.15, 3.15)
    text(s, 4.35, 3.28, 2.2, 0.3, "data", size=9, color=MUTED, italic=True)
    text(s, 8.55, 3.28, 2.2, 0.3, "context", size=9, color=MUTED, italic=True)
    callout(s, 3.30, 4.55, 6.75, 1.05, "The view is the boss",
            "It chooses which model to query, checks permissions, and picks the "
            "template. Models and templates never call each other.", tone="amber")
    footer(s, "01", len(prs.slides))
    notes(s, "MVT is Django's version of MVC. The model is not a database; it is "
             "Python code that describes a table. The view is a function. The "
             "template is HTML with placeholders. Ask: if the price is wrong on "
             "the page, where do you look first? Model data, then view, then "
             "template - in that order.")

    # Trace one URL
    s = new(prs)
    y = header(s, "01", "Trace one real request, line by line",
               "GET /product/bluetooth-speaker/")
    steps = [
        ("1", "config/urls.py", "`\"\"` matches and hands the rest to store.urls."),
        ("2", "store/urls.py", "`product/<slug:slug>/` captures bluetooth-speaker."),
        ("3", "views.product_detail", "Receives request and slug as arguments."),
        ("4", "Product.objects...", "Queries PostgreSQL for that slug and is_active."),
        ("5", "render(...)", "Fills product_detail.html with {product, related}."),
        ("6", "HTTP 200", "Browser receives HTML, CSS and image URLs."),
    ]
    sy = y + 0.15
    for i, (num, where, what) in enumerate(steps):
        yy = sy + i * 0.83
        rect(s, 0.65, yy, 0.46, 0.46, fill=INK, line=None, radius=0.5)
        text(s, 0.65, yy + 0.10, 0.46, 0.26, num, size=12, color=PAPER,
             bold=True, align=PP_ALIGN.CENTER)
        text(s, 1.30, yy + 0.02, 3.4, 0.30, where, size=12.5, color=INK,
             bold=True)
        text(s, 4.55, yy + 0.02, 8.0, 0.45, what, size=11.5, color=MUTED)
    footer(s, "01", len(prs.slides))
    notes(s, "This is the slide to keep returning to. Every page in the shop is "
             "a variation of these six steps. The two arguments to the view - "
             "request and slug - come straight from the URL pattern. Ask interns "
             "to find the matching line in store/urls.py and read it aloud.")

    two_col_cards(
        prs, "01", "Project vs app",
        ("PROJECT", "config/",
         ["Site-wide settings", "Root URL file", "Database configuration",
          "WSGI/ASGI entry points", "One project per website"]),
        ("APP", "store/",
         ["One feature area", "Models, views, URLs", "Templates and tests",
          "Can be reused in another project", "This shop has exactly one"]),
        subtitle="A project is the building. An app is a department inside it.",
        note="The building/department analogy works. settings.py belongs to the "
             "building; models.py belongs to the shop department. You could add "
             "a blog app tomorrow without rewriting the shop. Ask: where would "
             "the blog's models live? In blog/models.py, not store/models.py.",
    )

    cards_slide(
        prs, "01", "The five files you will edit every day",
        [
            ("ROUTES", "config/urls.py", "The front door. Sends each URL to an app."),
            ("URLS", "store/urls.py", "Maps shop URLs to view functions."),
            ("DATA", "store/models.py", "Describes every table and relationship."),
            ("LOGIC", "store/views.py", "Fetches data, checks rules, returns a response."),
            ("DESIGN", "templates/", "HTML that turns data into a page."),
        ],
        subtitle="Learn these five and 80% of Django stops feeling mysterious.",
        cols=3,
        note="Point at the project on screen while naming each file. Interns "
             "should create a mental map: URLs call views, views use models, "
             "models return data, views pass data to templates. Ask them to "
             "bookmark these five files in VS Code.",
    )


# ---------------------------------------------------------------------------
# Module 2 - Project anatomy
# ---------------------------------------------------------------------------
def module_2(prs):
    section(prs, "02", "Project anatomy",
            "Every folder and every file: what it is for, what lives inside, "
            "and what breaks if you delete it.", "Days 2-3", "02")

    tree = """verdia-single-vendor/
├── manage.py                  # command-line entry point
├── requirements.txt           # pip packages + versions
├── .env                       # PostgreSQL credentials (git-ignored)
├── scripts/ + .pgdata/        # database helpers + local cluster
├── config/                    # THE PROJECT
│   ├── settings.py            # apps, templates, database, shop rules
│   ├── urls.py                # root URL dispatcher
│   ├── wsgi.py                # production server entry point
│   └── asgi.py                # async server entry point
├── store/                     # THE APP
│   ├── models.py              # Category, Product, CartItem, Order, OrderItem
│   ├── views.py               # every page's Python logic
│   ├── urls.py                # shop URL patterns
│   ├── forms.py               # register, login, checkout forms
│   ├── admin.py               # how Django admin displays our models
│   ├── context_processors.py  # cart badge + categories on every page
│   ├── tests.py               # 7 automated checks
│   ├── migrations/            # database change history
│   └── management/commands/   # seed_products.py
├── templates/
│   ├── base.html              # shared shell: navbar, messages, footer
│   └── store/                 # one template per page
├── static/css/style.css       # small custom design layer
└── media/                     # uploaded product photos (created on upload)"""
    full_code_slide(
        prs, "02", "The whole project on one screen", "folder tree", tree,
        lang="text",
        note="Do not read every line. Point at the three top-level ideas: config "
             "is the project, store is the app, templates/static/media are "
             "assets. Tell interns this is the map they will use for the next 30 "
             "days. Ask them to count the files they will personally edit: about "
             "15, not 100.",
    )

    code_slide(
        prs, "02", "manage.py - the remote control",
        "manage.py",
        "#!/usr/bin/env python\n"
        "\"\"\"Django's command-line utility.\"\"\"\n"
        "import os\n"
        "import sys\n\n"
        "def main():\n"
        "    os.environ.setdefault(\n"
        "        'DJANGO_SETTINGS_MODULE', 'config.settings'\n"
        "    )\n"
        "    from django.core.management import (\n"
        "        execute_from_command_line\n"
        "    )\n"
        "    execute_from_command_line(sys.argv)\n\n"
        "if __name__ == '__main__':\n"
        "    main()",
        [
            "`python manage.py <command>` runs Django tools.",
            "It points Django at `config.settings`.",
            "`sys.argv` carries the words you typed.",
            "You almost never edit this file.",
        ],
        why="Every command - runserver, migrate, test, seed_products - enters "
            "Django through this small script.",
        mistake="Editing manage.py to “fix” an import. Put project code in the "
                "app instead.",
        note="Show `python manage.py help`. Explain that manage.py is a thin "
             "wrapper: it sets the settings module and passes your command to "
             "Django. Ask: what does `python manage.py migrate` do differently "
             "from `python manage.py runserver`? Both use the same entry point.",
    )

    code_slide(
        prs, "02", "config/settings.py - the control panel",
        "config/settings.py",
        "from pathlib import Path\n\n"
        "BASE_DIR = Path(__file__).resolve().parent.parent\n\n"
        "INSTALLED_APPS = [\n"
        "    \"django.contrib.admin\",\n"
        "    # ... Django's own apps ...\n"
        "    \"store\",\n"
        "]\n\n"
        "TEMPLATES[0][\"DIRS\"] = [BASE_DIR / \"templates\"]\n"
        "STATICFILES_DIRS = [BASE_DIR / \"static\"]\n"
        "MEDIA_ROOT = BASE_DIR / \"media\"",
        [
            "`BASE_DIR` is the folder that contains manage.py.",
            "`INSTALLED_APPS` switches features on.",
            "`TEMPLATES` says where HTML lives.",
            "`STATIC` vs `MEDIA`: our files vs user uploads.",
        ],
        why="One file connects the project, the app, the database, the templates "
            "and the design assets.",
        mistake="A wrong BASE_DIR makes Django look for templates and the "
                "database in the wrong folder.",
        note="Do not read the whole file. Show the top, then jump to the five "
             "sections we will change. Explain that settings is just a Python "
             "module; there is no magic. Ask: why does BASE_DIR use parent.parent? "
             "Because settings.py lives two levels below the project root.",
    )

    code_slide(
        prs, "02", "config/urls.py - the front door",
        "config/urls.py",
        "from django.conf import settings\n"
        "from django.conf.urls.static import static\n"
        "from django.contrib import admin\n"
        "from django.urls import include, path\n\n"
        "urlpatterns = [\n"
        "    path(\"admin/\", admin.site.urls),\n"
        "    path(\"\", include(\"store.urls\")),\n"
        "]\n\n"
        "if settings.DEBUG:\n"
        "    urlpatterns += static(\n"
        "        settings.MEDIA_URL,\n"
        "        document_root=settings.MEDIA_ROOT,\n"
        "    )",
        [
            "`admin/` belongs to Django's built-in admin.",
            "`\"\"` sends every other URL to the store app.",
            "`include()` keeps the shop routes in store/urls.py.",
            "The static block serves uploaded images in development.",
        ],
        why="A single front door that delegates. The shop's routes stay inside "
            "the app instead of bloating the project file.",
        mistake="Putting every shop URL here. It works, but the app becomes "
                "hard to reuse and the file grows forever.",
        note="Explain delegation with a hotel reception: the root URL file points "
             "you to the right department. `include` is the hand-off. Ask: which "
             "file would you edit to add /about/? Root urls if it is site-wide, "
             "store/urls.py if it belongs to the shop.",
    )

    cards_slide(
        prs, "02", "config/wsgi.py and config/asgi.py",
        [
            ("DEPLOYMENT", "wsgi.py",
             "The traditional entry point used by Gunicorn, uWSGI and most "
             "production servers. You rarely touch it."),
            ("ASYNC", "asgi.py",
             "The modern async entry point for WebSockets and async servers. "
             "Not needed for this project, but Django creates it."),
            ("LOCAL DEV", "runserver",
             "The development server uses Django's own WSGI handler. That is "
             "why you can ignore both files while learning."),
        ],
        subtitle="Two adapters between Django and the outside world.",
        note="Interns often panic when they see files they do not understand. "
             "Reassure them: wsgi and asgi are generated boilerplate. You only "
             "care when you deploy. For now, leave them alone. Ask: which file "
             "does runserver use? The WSGI application.",
    )

    code_slide(
        prs, "02", "store/apps.py - the app's identity card",
        "store/apps.py",
        "from django.apps import AppConfig\n\n\n"
        "class StoreConfig(AppConfig):\n"
        "    default_auto_field = \"django.db.models.BigAutoField\"\n"
        "    name = \"store\"",
        [
            "Every app has an AppConfig.",
            "`name` must match the folder name.",
            "Django uses it for the admin and app registry.",
            "You can add a `verbose_name` for a prettier label.",
        ],
        why="`INSTALLED_APPS = [\"store\"]` finds this class and registers the "
            "app with Django.",
        mistake="Renaming the folder without updating `name`. Django then "
                "cannot find the app.",
        note="This is a small but important file. Show that the string in "
             "settings matches the string here. If they ever rename the app, "
             "both must change. Ask: what happens if `name` is wrong? Django "
             "raises ImproperlyConfigured and refuses to start.",
    )

    bullets_slide(
        prs, "02", "store/models.py - the database, in Python",
        [
            "Five classes: Category, Product, CartItem, Order, OrderItem.",
            "Each class becomes one database table.",
            "Each attribute becomes one column.",
            "Foreign keys become relationships between tables.",
            "Methods add behaviour: slugs, totals, image fallbacks.",
            ("We open this file properly in Module 4.", 1),
            "Nothing here draws a page. It only describes and protects data.",
        ],
        subtitle="Models are the single source of truth for the shop's data.",
        note="Keep this high-level; the deep dive is Module 4. Emphasise that a "
             "model is not a table yet - `migrate` turns it into one. Ask: if "
             "you add a `rating` field to Product, what must you run next? "
             "makemigrations and migrate.",
    )

    bullets_slide(
        prs, "02", "store/views.py - the decision makers",
        [
            "One function per page or action.",
            "Each view receives `request` and returns a response.",
            "It queries models, applies rules, and chooses a template.",
            "`home`, `product_list`, `product_detail` are read-only pages.",
            "Cart views change data and redirect.",
            "Checkout is the most important view in the project.",
            ("Every function is explained in Modules 5, 8 and 9.", 1),
        ],
        subtitle="If a rule can be broken, it must be enforced here.",
        note="Views are where permissions, stock checks and totals live. "
             "Templates only display what the view gives them. Ask: can a "
             "template secretly change the price? No - templates cannot write "
             "to the database. That is why validation belongs in the view.",
    )

    code_slide(
        prs, "02", "store/urls.py - the shop's switchboard",
        "store/urls.py",
        "from django.urls import path\n"
        "from . import views\n\n"
        "urlpatterns = [\n"
        "    path(\"\", views.home, name=\"home\"),\n"
        "    path(\"shop/\", views.product_list, name=\"product_list\"),\n"
        "    path(\"product/<slug:slug>/\", views.product_detail,\n"
        "         name=\"product_detail\"),\n"
        "    path(\"cart/\", views.cart_view, name=\"cart\"),\n"
        "    path(\"checkout/\", views.checkout, name=\"checkout\"),\n"
        "    path(\"dashboard/\", views.dashboard, name=\"dashboard\"),\n"
        "]",
        [
            "The full file has 18 patterns.",
            "Each line maps a URL to one function.",
            "`name=` lets templates link without hard-coding URLs.",
            "Converters like `<int:pk>` validate the address.",
        ],
        why="URLs are the public API of your site. Changing one breaks every "
            "link and bookmark that used it.",
        mistake="Hard-coding `/product/yoga-mat/` in a template. Use "
                "`{% url 'product_detail' product.slug %}`.",
        note="Show the real file and point out the sections: catalog, cart, "
             "checkout, auth, dashboard. Ask: why is `name=` useful? Because "
             "the template says the URL's name, not its shape, so you can change "
             "the path later without hunting through HTML.",
    )

    cards_slide(
        prs, "02", "The supporting cast in store/",
        [
            ("FORMS", "forms.py",
             "RegisterForm, LoginForm, CheckoutForm. Validates input and adds "
             "Bootstrap classes."),
            ("ADMIN", "admin.py",
             "Configures the built-in admin: columns, filters, inlines, search."),
            ("SHARED DATA", "context_processors.py",
             "Adds the cart badge, categories and shop rules to every template."),
            ("QUALITY", "tests.py",
             "Seven tests that prove the main flow still works after changes."),
            ("HISTORY", "migrations/",
             "One file per database change. Part of your code; commit it."),
            ("DEMO DATA", "management/commands/",
             "seed_products.py creates categories, products and demo users."),
        ],
        subtitle="Small files, big jobs. Each one has a single responsibility.",
        cols=3,
        note="Point out the pattern: each file answers one question. Forms: is "
             "the input valid? Admin: how does the owner manage data? Context "
             "processor: what does every page need? Tests: did we break "
             "anything? Ask which file they would open to change the admin "
             "columns. Answer: admin.py.",
    )

    bullets_slide(
        prs, "02", "migrations/ - the database's Git history",
        [
            "`0001_initial.py` is generated from models.py.",
            "It records the first version of every table.",
            "`makemigrations` writes a new migration file.",
            "`migrate` applies it to the database.",
            "Never edit an applied migration by hand.",
            "Commit migrations with the code that needs them.",
            ("If lost in development: reset the data or database, redo.", 1),
        ],
        subtitle="Migrations let a database change safely, step by step.",
        note="Use the Git analogy: models.py is the source, migrations are the "
             "commits, the live database is the checked-out result. You do not edit "
             "history; you add a new migration. Ask: a teammate pulls your code "
             "but forgets `migrate`. What error do they see? `no such table`.",
    )

    code_slide(
        prs, "02", "management/commands/seed_products.py",
        "store/management/commands/seed_products.py",
        "class Command(BaseCommand):\n"
        "    help = \"Create demo data and users.\"\n\n"
        "    def handle(self, *args, **options):\n"
        "        for name in CATEGORIES:\n"
        "            Category.objects.get_or_create(name=name)\n\n"
        "        for item in PRODUCTS:\n"
        "            Product.objects.update_or_create(\n"
        "                slug=item[\"slug\"],\n"
        "                defaults={...},\n"
        "            )\n\n"
        "        admin.set_password(\"Admin@123\")\n"
        "        admin.save()",
        [
            "Any file in management/commands becomes a manage.py command.",
            "The filename becomes the command name.",
            "`get_or_create` and `update_or_create` are idempotent.",
            "Perfect for classrooms: everyone starts with the same shop.",
        ],
        why="A new intern can run one command and get a full shop instead of "
            "typing ten products by hand.",
        mistake="Running seeds twice and creating duplicates. Use "
                "`get_or_create` keyed on a unique field such as slug.",
        note="Show the command in action: `python manage.py seed_products`. Then "
             "run it twice and show there are still 10 products, not 20. That is "
             "idempotence. Ask: why key on slug instead of name? Because slug is "
             "unique and stable.",
    )

    code_slide(
        prs, "02", "templates/base.html - the shared shell",
        "templates/base.html",
        "{% load static %}\n"
        "<!doctype html>\n"
        "<html lang=\"en\">\n"
        "<head>\n"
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
            "Every page extends this file.",
            "The navbar, messages and footer are written once.",
            "Child templates fill the `content` block.",
            "Bootstrap and our CSS load here, once.",
        ],
        why="Without inheritance, changing the navbar means editing 12 files. "
            "With it, you edit one.",
        mistake="Forgetting `{% extends \"base.html\" %}` at the top of a child "
                "template, then wondering why the navbar disappeared.",
        lang="html",
        note="Open two templates side by side: base.html and home.html. Show the "
             "extends line and the block. Change the footer text once, refresh "
             "every page, and watch all pages update. That is the payoff. Ask: "
             "where does the cart badge live? In base.html, fed by the context "
             "processor.",
    )

    cards_slide(
        prs, "02", "templates/store/ - one file per page",
        [
            ("ENTRY", "home.html", "Hero, categories, featured products."),
            ("CATALOGUE", "product_list.html", "Search, filter, sort, pagination."),
            ("DETAIL", "product_detail.html", "Image, price, stock, add to cart."),
            ("TRANSACTION", "cart.html, checkout.html", "Line items, totals, shipping form."),
            ("ACCOUNT", "login.html, register.html", "Two small forms."),
            ("AFTER SALE", "order_*.html", "Success, history, detail."),
            ("OWNER", "dashboard.html", "KPIs, low stock, recent orders."),
            ("REUSE", "_product_card.html", "Included by home and list pages."),
        ],
        subtitle="The underscore means “partial”: a snippet, not a full page.",
        cols=4,
        note="The store/ folder inside templates mirrors the app. Point out "
             "_product_card.html: it is included, not extended. Ask: if you "
             "change the card design, how many pages update? Home, list and "
             "detail all include it.",
    )

    cards_slide(
        prs, "02", "static/, media/, .env, requirements.txt",
        [
            ("OUR FILES", "static/",
             "CSS and images we write. Served by Django in development. "
             "Collected into one folder in production."),
            ("USER FILES", "media/",
             "Uploaded product photos. Created automatically when the first "
             "image is uploaded. Never commit this folder."),
            ("DATA", "PostgreSQL",
             "A real database server on port 5433. `migrate` creates the tables. "
             "The local cluster lives in `.pgdata/`, which is git-ignored."),
            ("REPRODUCE", "requirements.txt",
             "`pip freeze` output. A classmate runs `pip install -r` and gets "
             "the same packages."),
        ],
        subtitle="Four things beginners often confuse. Keep them separate.",
        note="Static vs media is the classic interview question. Static is code "
             "we ship; media is content users upload. Show the folder after "
             "uploading a product image. Ask: why is `.env` git-ignored? It "
             "holds database credentials, which differ per machine and must "
             "never be committed.",
    )

    table_slide(
        prs, "02", "Where does a new file go?",
        ["You are adding...", "Folder", "Example"],
        [
            ["A new database table", "store/models.py", "Review"],
            ["A new page", "store/views.py + urls.py + templates/store/", "About page"],
            ["A new form", "store/forms.py", "Coupon form"],
            ["Admin columns or filters", "store/admin.py", "Product rating column"],
            ["A value needed on every page", "store/context_processors.py", "Cart count"],
            ["A CSS tweak", "static/css/style.css", "Card hover"],
            ["An uploaded image", "media/ (automatic)", "product photo"],
            ["A repeatable setup task", "store/management/commands/", "seed data"],
        ],
        widths=[3.7, 4.4, 3.0],
        subtitle="This table prevents 90% of “where do I put this?” questions.",
        note="Make interns screenshot this. It is the practical version of the "
             "folder tree. Ask them to classify three tasks: add a wishlist, "
             "change the navbar colour, import products from CSV. Answers: new "
             "model + views + templates; CSS; management command.",
    )


# ---------------------------------------------------------------------------
# Module 3 - Settings
# ---------------------------------------------------------------------------
def module_3(prs):
    section(prs, "03", "Settings: the control panel",
            "The handful of lines that connect apps, templates, static files, "
            "the database and the shop's money rules.", "Day 3", "03")

    code_slide(
        prs, "03", "INSTALLED_APPS - switch features on",
        "config/settings.py",
        "INSTALLED_APPS = [\n"
        "    \"django.contrib.admin\",\n"
        "    \"django.contrib.auth\",\n"
        "    \"django.contrib.contenttypes\",\n"
        "    \"django.contrib.sessions\",\n"
        "    \"django.contrib.messages\",\n"
        "    \"django.contrib.staticfiles\",\n"
        "    \"store\",\n"
        "]",
        [
            "Django's six contrib apps give admin, auth, sessions and more.",
            "`store` is the only line we added.",
            "Order rarely matters, but keep Django first.",
            "An app must be here to use its models and admin.",
        ],
        why="Forgetting one line causes two classic errors: “no such table” "
            "and “template not found”.",
        mistake="Adding the app but forgetting to run `migrate`. The app is on, "
                "but its tables do not exist yet.",
        note="Explain each contrib app in one phrase: admin = owner screens, "
             "auth = users and passwords, contenttypes = model metadata, "
             "sessions = login memory, messages = flash alerts, staticfiles = "
             "CSS/images. Ask: which line did we add? Only store.",
    )

    code_slide(
        prs, "03", "TEMPLATES - where Django looks for HTML",
        "config/settings.py",
        "TEMPLATES = [\n"
        "    {\n"
        "        \"BACKEND\": \"django.template.backends.django.DjangoTemplates\",\n"
        "        \"DIRS\": [BASE_DIR / \"templates\"],\n"
        "        \"APP_DIRS\": True,\n"
        "        \"OPTIONS\": {\n"
        "            \"context_processors\": [\n"
        "                \"django.template.context_processors.request\",\n"
        "                \"django.contrib.auth.context_processors.auth\",\n"
        "                \"django.contrib.messages.context_processors.messages\",\n"
        "                \"store.context_processors.store_extras\",\n"
        "            ],\n"
        "        },\n"
        "    },\n"
        "]",
        [
            "`DIRS` is our top-level templates/ folder.",
            "`APP_DIRS` also allows templates inside apps.",
            "Context processors inject data into every template.",
            "The last line is ours: cart badge + categories.",
        ],
        why="`TemplateDoesNotExist` is almost always a wrong DIRS path or a "
            "file saved in the wrong folder.",
        mistake="Saving `home.html` in templates/ instead of templates/store/. "
                "The view asks for `store/home.html`.",
        note="Trace the lookup: the view says `store/home.html`, Django checks "
             "DIRS first, so it opens templates/store/home.html. The context "
             "processor line is how every page knows the cart count. Ask: where "
             "would you add a global site announcement? A new context processor "
             "or the existing one.",
    )

    two_col_cards(
        prs, "03", "Static vs media: do not mix them",
        ("STATIC", "Files we write",
         ["CSS, our own JS, logos", "Lives in static/", "STATICFILES_DIRS",
          "Served at /static/", "Collected for production", "Safe to commit"]),
        ("MEDIA", "Files users upload",
         ["Product photos from admin", "Lives in media/", "MEDIA_ROOT",
          "Served at /media/ in dev", "Not collected by collectstatic",
          "Never commit to Git"]),
        subtitle="The rule: did we create it, or did a user upload it?",
        note="Show the actual settings lines. Explain that in production Nginx "
             "or S3 serves media, not Django. Ask: a developer adds a logo to "
             "the navbar. Static or media? Static. A customer uploads a return "
             "receipt? Media.",
    )

    code_slide(
        prs, "03", "DATABASES - a real server, not a file",
        "config/settings.py",
        "DATABASES = {\n"
        "    \"default\": {\n"
        "        \"ENGINE\": \"django.db.backends.postgresql\",\n"
        "        \"NAME\": os.environ.get(\"DB_NAME\", \"verdia_db\"),\n"
        "        \"USER\": os.environ.get(\"DB_USER\", \"verdia_user\"),\n"
        "        \"PASSWORD\": os.environ.get(\"DB_PASSWORD\", \"verdia123\"),\n"
        "        \"HOST\": os.environ.get(\"DB_HOST\", \"127.0.0.1\"),\n"
        "        \"PORT\": os.environ.get(\"DB_PORT\", \"5433\"),\n"
        "    }\n"
        "}",
        [
            "Credentials come from .env via python-dotenv.",
            "PostgreSQL runs as a server: start it before Django.",
            "Port 5433 isolates the class cluster from 5432.",
            "Changing host, port or provider changes only this block.",
        ],
        why="A real database server handles concurrent users and matches "
            "production. The Django code barely changes when the server moves.",
        mistake="Committing .env or hard-coding the password. The file is "
                "git-ignored for a reason.",
        note="Open .env and settings side by side. Explain os.environ.get: use "
             "the environment value if set, otherwise a local default. Run "
             "scripts\\start_postgres.ps1 and show pg_isready. Ask: why not "
             "hard-code the password? Secrets differ per machine and must not "
             "reach Git. Ask: what happens if PostgreSQL is stopped? Django "
             "fails with connection refused on port 5433.",
    )

    code_slide(
        prs, "03", "Login redirects and the shop's money rules",
        "config/settings.py",
        "LOGIN_URL = \"login\"\n"
        "LOGIN_REDIRECT_URL = \"home\"\n"
        "LOGOUT_REDIRECT_URL = \"home\"\n\n"
        "SHIPPING_FEE = 49          # rupees\n"
        "FREE_SHIPPING_ABOVE = 999  # rupees\n"
        "TAX_RATE = 0.05            # 5% GST",
        [
            "`LOGIN_URL` is where @login_required sends guests.",
            "The two redirects control what happens after login/logout.",
            "Money rules live in one place, not inside templates.",
            "Changing FREE_SHIPPING_ABOVE updates cart, checkout and footer.",
        ],
        why="Business rules change. Keeping them in settings means one edit, "
            "not a hunt through views and HTML.",
        mistake="Hard-coding ₹49 in five templates. Then marketing changes the "
                "fee and three pages show the old number.",
        note="Ask: if we raise free shipping to ₹1,499, which files change? Only "
             "settings.py - because views and templates read the setting. That "
             "is the power of a single source of truth. Tie it back to the "
             "footer in base.html.",
    )

    table_slide(
        prs, "03", "Security lines you must understand",
        ["Setting", "Now", "Before production"],
        [
            ["SECRET_KEY", "Teaching key in code", "Read from environment variable"],
            ["DEBUG", "True", "False - never show tracebacks to users"],
            ["ALLOWED_HOSTS", "127.0.0.1, localhost", "Your real domain"],
            ["CSRF", "On by default", "Keep it on; use {% csrf_token %}"],
            ["Passwords", "Hashed by Django", "Never store plain text"],
            ["Admin URL", "/admin/", "Consider a less obvious path + strong users"],
        ],
        widths=[2.4, 3.6, 6.0],
        subtitle="This project is built for learning. These are the first production changes.",
        note="Do not scare them, but be honest. DEBUG=True shows source code and "
             "settings in error pages. The teaching SECRET_KEY is public in the "
             "repo. Before deploying, change both. Ask: what is the danger of "
             "committing a real SECRET_KEY? Anyone can forge sessions.",
    )

    bullets_slide(
        prs, "03", "Settings checklist before you code a feature",
        [
            "Is the app in INSTALLED_APPS?",
            "Did you run migrate after changing models?",
            "Is PostgreSQL running on port 5433?",
            "Is the template inside templates/store/?",
            "Does the view return the exact template path?",
            "Is the image in media/ or an external image_url?",
            "Do money rules come from settings, not magic numbers?",
        ],
        subtitle="Six questions that solve most beginner bugs.",
        tone="ink",
        note="Make this a ritual. When something does not appear, walk the six "
             "questions in order. It teaches debugging as a process, not "
             "guessing. Ask interns to keep this slide open during the first "
             "week. The answer to most issues is question one or two.",
    )
