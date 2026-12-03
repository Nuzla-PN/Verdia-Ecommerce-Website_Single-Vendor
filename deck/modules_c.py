"""Modules 8-11, appendix and closing."""
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from theme import (
    AMBER, AMBER_BG, BLUE, BLUE_BG, GREEN, GREEN_BG, INK, LINE, MUTED, PAPER,
    RED, RED_BG, SAGE, SAND, WHITE, arrow, bullets, bullets_slide, callout,
    card, cards_slide, code_box, code_slide, flow, footer, full_code_slide,
    header, new, notes, rect, section, slide_bg, screenshot_slide, stat_row,
    table_slide, text, two_col_cards,
)


# ---------------------------------------------------------------------------
# Module 8 - Cart
# ---------------------------------------------------------------------------
def module_8(prs):
    section(prs, "08", "The shopping cart",
            "Store cart lines in the database, guard the stock, and calculate "
            "shipping and tax with exact decimals.", "Days 15-18", "08")

    two_col_cards(
        prs, "08", "Why the cart lives in the database",
        ("SESSION CART", "Store a dict in the cookie",
         ["Simple at first", "Lost when the session expires", "Hard to query",
          "Cannot show “your cart” after login", "No stock validation",
          "Gets large and fragile"]),
        ("DATABASE CART", "One row per user + product",
         ["Survives logout and device changes", "Easy to query and report",
          "Stock checks are natural", "One row per product via constraint",
          "Works with the admin", "The choice for this project"]),
        subtitle="A cart is data, not a temporary UI state.",
        note="Beginners often reach for sessions because they are easy. Explain "
             "the failure: log in on your phone, the cart disappears. The "
             "database cart is slightly more code but behaves like a real shop. "
             "Ask: what happens to a guest's cart? They must log in first - a "
             "deliberate simplification.",
    )

    code_slide(
        prs, "08", "add_to_cart() - the happy path",
        "store/views.py",
        "@login_required\n"
        "@require_POST\n"
        "def add_to_cart(request, product_id):\n"
        "    product = get_object_or_404(\n"
        "        Product, pk=product_id, is_active=True)\n\n"
        "    try:\n"
        "        quantity = max(1, int(request.POST.get(\"quantity\", 1)))\n"
        "    except (TypeError, ValueError):\n"
        "        quantity = 1\n\n"
        "    item, created = CartItem.objects.get_or_create(\n"
        "        user=request.user,\n"
        "        product=product,\n"
        "        defaults={\"quantity\": min(quantity, product.stock)},\n"
        "    )\n"
        "    if not created:\n"
        "        item.quantity = min(item.quantity + quantity,\n"
        "                            product.stock)\n"
        "        item.save(update_fields=[\"quantity\"])",
        [
            "`@require_POST` blocks GET requests.",
            "Invalid quantity falls back to 1, never crashes.",
            "`get_or_create` implements “one line per product”.",
            "`min(..., stock)` caps the quantity.",
        ],
        why="Adding the same product twice should update the line, not create a "
            "duplicate. The unique constraint and get_or_create work together.",
        mistake="Trusting `request.POST[\"quantity\"]`. A missing or non-numeric "
                "value raises an exception.",
        note="Click Add to cart twice and show quantity becomes 2. Then try "
             "quantity=999 and show it caps at stock. Ask: why is the view POST "
             "only? Because GET should never change data - a link preview could "
             "add items.",
    )

    code_slide(
        prs, "08", "add_to_cart() - stock and feedback",
        "store/views.py",
        "    if product.stock <= 0:\n"
        "        messages.error(request, \"Out of stock.\")\n"
        "        return redirect(product.get_absolute_url())\n\n"
        "    # ... quantity parsing and get_or_create ...\n\n"
        "    if not created:\n"
        "        item.quantity = min(item.quantity + quantity,\n"
        "                            product.stock)\n"
        "        item.save(update_fields=[\"quantity\"])\n"
        "        if item.quantity >= product.stock:\n"
        "            messages.warning(\n"
        "                request, f\"Only {product.stock} left.\")\n\n"
        "    messages.success(request, f\"{product.name} added.\")\n"
        "    return redirect(\"cart\")",
        [
            "Out-of-stock products are rejected early.",
            "The warning fires when the cap is reached.",
            "`messages` uses Bootstrap alert classes.",
            "Redirect after POST avoids duplicate adds on refresh.",
        ],
        why="The customer must always know what happened. Silent failures feel "
            "like a broken button.",
        mistake="Returning `render` instead of `redirect` after a POST. Refresh "
                "resubmits and adds the item again.",
        note="Show the three message styles: success green, warning yellow, "
             "error red. They are mapped in MESSAGE_TAGS in settings. Ask: why "
             "does the success message mention the product name? Specific "
             "feedback builds trust.",
    )

    code_slide(
        prs, "08", "Update and remove - ownership is the rule",
        "store/views.py",
        "@login_required\n"
        "@require_POST\n"
        "def update_cart(request, item_id):\n"
        "    item = get_object_or_404(\n"
        "        CartItem, pk=item_id, user=request.user)\n"
        "    try:\n"
        "        quantity = int(request.POST.get(\"quantity\", 1))\n"
        "    except (TypeError, ValueError):\n"
        "        quantity = 1\n\n"
        "    if quantity <= 0:\n"
        "        item.delete()\n"
        "    else:\n"
        "        item.quantity = min(quantity, item.product.stock)\n"
        "        item.save(update_fields=[\"quantity\"])\n"
        "    return redirect(\"cart\")\n\n"
        "@login_required\n"
        "@require_POST\n"
        "def remove_from_cart(request, item_id):\n"
        "    item = get_object_or_404(\n"
        "        CartItem, pk=item_id, user=request.user)\n"
        "    item.delete()\n"
        "    return redirect(\"cart\")",
        [
            "The `user=request.user` filter is a security check.",
            "Without it, user A could edit user B's cart by guessing IDs.",
            "Quantity 0 is treated as remove.",
            "Stock is enforced on every update.",
        ],
        why="Never trust an ID from the URL. Always scope the lookup to the "
            "logged-in user.",
        mistake="`get_object_or_404(CartItem, pk=item_id)` with no user filter. "
                "That is an insecure direct object reference.",
        note="Log in as demo, add an item, then copy the item ID. Try to edit it "
             "as another user - you get 404. Ask: why 404 instead of 403? Because "
             "we do not reveal that the row exists. This is a real security "
             "habit, not paranoia.",
    )

    code_slide(
        prs, "08", "cart_totals() - one place for the maths",
        "store/views.py",
        "def cart_totals(user):\n"
        "    items = CartItem.objects.filter(\n"
        "        user=user).select_related(\"product\")\n"
        "    subtotal = sum(\n"
        "        (item.line_total for item in items), Decimal(\"0.00\"))\n\n"
        "    free_above = Decimal(settings.FREE_SHIPPING_ABOVE)\n"
        "    shipping = (\n"
        "        Decimal(\"0.00\")\n"
        "        if subtotal >= free_above\n"
        "        else Decimal(settings.SHIPPING_FEE)\n"
        "    )\n"
        "    tax = (subtotal * Decimal(str(settings.TAX_RATE)))\n"
        "    tax = tax.quantize(Decimal(\"0.01\"))\n"
        "    total = subtotal + shipping + tax\n\n"
        "    return items, {\"subtotal\": subtotal, \"shipping\": shipping,\n"
        "                    \"tax\": tax, \"total\": total}",
        [
            "One function feeds the cart, checkout and order.",
            "`select_related` fetches products in the same query.",
            "Free shipping is a threshold, not a coupon.",
            "Tax is calculated on the subtotal only.",
        ],
        why="If the cart and checkout calculate totals differently, customers "
            "see one number and pay another. One function prevents that.",
        mistake="Calculating tax on subtotal + shipping. Decide the rule, write "
                "it once, and test it.",
        note="This is the single most important function for trust. Ask: where "
             "else is cart_totals called? In cart_view and checkout. That is why "
             "the numbers always agree. If you change the shipping rule, both "
             "pages change together.",
    )

    # Money walkthrough
    s = new(prs)
    y = header(s, "08", "Work the maths by hand",
               "Subtotal → shipping → 5% tax → total. Three real carts.")
    examples = [
        ("₹500 cart", "₹500.00", "₹49.00", "₹25.00", "₹574.00",
         "Below ₹999, so flat shipping applies."),
        ("₹999 cart", "₹999.00", "₹0.00", "₹49.95", "₹1,048.95",
         "Exactly at the threshold: free shipping."),
        ("₹1,200 cart", "₹1,200.00", "₹0.00", "₹60.00", "₹1,260.00",
         "Above ₹999: free shipping, tax on subtotal."),
    ]
    for i, (label, sub, ship, tax, total, note_text) in enumerate(examples):
        bx = 0.65 + i * 4.02
        rect(s, bx, y + 0.15, 3.78, 4.12, fill=WHITE, line=LINE, radius=0.07)
        text(s, bx + 0.24, y + 0.38, 3.30, 0.34, label, size=18, color=INK,
             bold=True)
        rows = [("Subtotal", sub), ("Shipping", ship), ("Tax 5%", tax),
                ("Total", total)]
        for j, (k, v) in enumerate(rows):
            yy = y + 0.98 + j * 0.58
            text(s, bx + 0.24, yy, 1.55, 0.28, k, size=11, color=MUTED)
            text(s, bx + 1.80, yy, 1.70, 0.28, v, size=12 if j < 3 else 14,
                 color=INK, bold=(j == 3), align=PP_ALIGN.RIGHT)
            if j < 3:
                ln = s.shapes.add_connector(
                    1, Inches(bx + 0.24), Inches(yy + 0.38),
                    Inches(bx + 3.52), Inches(yy + 0.38))
                ln.line.color.rgb = LINE
                ln.line.width = Pt(0.5)
        text(s, bx + 0.24, y + 3.36, 3.30, 0.60, note_text, size=9.5,
             color=MUTED, spacing=1.08)
    callout(s, 0.65, y + 4.32, 12.03, 0.70, "Check yourself",
            "The test suite asserts ₹2,000 subtotal → ₹2,100 total: free "
            "shipping + ₹100 tax. If your code disagrees, fix the code.",
            tone="amber")
    footer(s, "08", len(prs.slides))
    notes(s, "Do this on the whiteboard too. The threshold is the tricky part: "
             "₹999 exactly gets free shipping because the rule is >=. Tax is on "
             "the subtotal, not the total. Walk each column. Ask: which cart "
             "pays the most shipping? The ₹500 one, even though it is the "
             "smallest - flat fees hurt small baskets.")

    screenshot_slide(
        prs, "08", "Checkpoint - the cart page",
        "http://127.0.0.1:8000/cart/",
        "Line items, quantity forms, totals, empty state.",
        [
            "Add two different products.",
            "Change quantity and press Update.",
            "Set quantity to 0 to remove.",
            "Check subtotal, shipping, tax, total.",
            "Refresh: no duplicate items.",
            "Log out and open /cart/ → login.",
        ],
        note="The cart is where most beginner bugs hide. Check the maths with a "
             "calculator. Common issues: tax shows many decimals (missing "
             "quantize/floatformat), shipping never free (threshold comparison "
             "wrong), duplicate rows (missing unique constraint). Ask interns to "
             "test the ₹999 boundary exactly.",
    )


# ---------------------------------------------------------------------------
# Module 9 - Checkout and orders
# ---------------------------------------------------------------------------
def module_9(prs):
    section(prs, "09", "Checkout and orders",
            "Validate the address, create the order atomically, reduce stock, "
            "and show the customer exactly what they bought.", "Days 19-23", "09")

    code_slide(
        prs, "09", "CheckoutForm - collect the shipping address",
        "store/forms.py",
        "class CheckoutForm(forms.Form):\n"
        "    full_name = forms.CharField(\n"
        "        max_length=120,\n"
        "        widget=forms.TextInput(\n"
        "            attrs={\"class\": \"form-control\"}))\n"
        "    email = forms.EmailField(\n"
        "        widget=forms.EmailInput(\n"
        "            attrs={\"class\": \"form-control\"}))\n"
        "    phone = forms.CharField(max_length=20)\n"
        "    address = forms.CharField(\n"
        "        widget=forms.Textarea(\n"
        "            attrs={\"class\": \"form-control\", \"rows\": 3}))\n"
        "    city = forms.CharField(max_length=80)\n"
        "    state = forms.CharField(max_length=80)\n"
        "    zip_code = forms.CharField(max_length=12)",
        [
            "A plain Form, not a ModelForm: no table for addresses.",
            "Every field gets Bootstrap's form-control class.",
            "EmailField and max_length validate for free.",
            "The view decides what to do with cleaned_data.",
        ],
        why="The address is copied into the order, so it does not need its own "
            "model. A simple form is the right tool.",
        mistake="Using a ModelForm for a model that does not exist. Not every "
                "form needs a table behind it.",
        note="Show the checkout page and submit an empty form. Django lists every "
             "error next to the field. Ask: where do these messages come from? "
             "The form, not the template. That is why validation belongs in "
             "forms.py.",
    )

    code_slide(
        prs, "09", "checkout() - guards before the order",
        "store/views.py",
        "@login_required\n"
        "def checkout(request):\n"
        "    items, totals = cart_totals(request.user)\n\n"
        "    if not items:\n"
        "        messages.info(request, \"Your cart is empty.\")\n"
        "        return redirect(\"product_list\")\n\n"
        "    if request.method == \"POST\":\n"
        "        form = CheckoutForm(request.POST)\n"
        "        if form.is_valid():\n"
        "            for item in items:\n"
        "                if item.quantity > item.product.stock:\n"
        "                    messages.error(\n"
        "                        request, \"Not enough stock.\")\n"
        "                    return redirect(\"cart\")\n"
        "            # ... create the order below ...\n"
        "    else:\n"
        "        form = CheckoutForm(initial={\n"
        "            \"full_name\": request.user.get_full_name()\n"
        "            or request.user.username,\n"
        "            \"email\": request.user.email,\n"
        "        })",
        [
            "Empty cart cannot reach checkout.",
            "The form is validated before any write.",
            "Stock is checked one final time.",
            "The GET form is pre-filled from the user profile.",
        ],
        why="Never create an order from unvalidated data. These guards prevent "
            "empty orders and overselling.",
        mistake="Skipping the final stock check because the cart already checked "
                "it. Stock can change while the customer types.",
        note="Explain the race: two customers check out the last item at the same "
             "time. The final check catches the second one. A production shop "
             "would also lock rows; for this project, the check plus transaction "
             "is enough. Ask: what happens to the cart if stock fails? It is "
             "kept so the customer can adjust.",
    )

    code_slide(
        prs, "09", "checkout() - the atomic write",
        "store/views.py",
        "            with transaction.atomic():\n"
        "                order = Order.objects.create(\n"
        "                    user=request.user,\n"
        "                    full_name=form.cleaned_data[\"full_name\"],\n"
        "                    email=form.cleaned_data[\"email\"],\n"
        "                    phone=form.cleaned_data[\"phone\"],\n"
        "                    address=form.cleaned_data[\"address\"],\n"
        "                    city=form.cleaned_data[\"city\"],\n"
        "                    state=form.cleaned_data[\"state\"],\n"
        "                    zip_code=form.cleaned_data[\"zip_code\"],\n"
        "                    subtotal=totals[\"subtotal\"],\n"
        "                    shipping=totals[\"shipping\"],\n"
        "                    tax=totals[\"tax\"],\n"
        "                    total=totals[\"total\"],\n"
        "                )\n"
        "                for item in items:\n"
        "                    OrderItem.objects.create(\n"
        "                        order=order, product=item.product,\n"
        "                        product_name=item.product.name,\n"
        "                        price=item.product.price,\n"
        "                        quantity=item.quantity)\n"
        "                    item.product.stock -= item.quantity\n"
        "                    item.product.save(update_fields=[\"stock\"])\n"
        "                items.delete()",
        [
            "`transaction.atomic()` is all-or-nothing.",
            "Order, items, stock and cart change together.",
            "A crash rolls everything back.",
            "The cart is deleted only after the order exists.",
        ],
        why="A half-finished order - money recorded but stock unchanged, or cart "
            "cleared but no order - is a data corruption bug.",
        mistake="Creating the order outside the block and the items inside. A "
                "failure leaves an empty order.",
        note="Explain the atomic block with a bank transfer: debit and credit "
             "must both happen or neither. Ask: what happens if the server "
             "crashes after Order.create but before items.delete? The "
             "transaction rolls back, the cart is intact, and the customer can "
             "try again. That is the guarantee.",
    )

    # Transaction flow
    s = new(prs)
    y = header(s, "09", "The checkout transaction, step by step",
               "Everything inside the block succeeds, or nothing is saved.")
    steps = [
        ("1", "Validate form", "address + email + phone"),
        ("2", "Check stock", "final guard before writing"),
        ("3", "BEGIN", "transaction.atomic()"),
        ("4", "Create order", "money snapshot"),
        ("5", "Create items", "product name + price copy"),
        ("6", "Reduce stock", "save each product"),
        ("7", "Clear cart", "delete rows"),
        ("8", "COMMIT", "all visible at once"),
    ]
    for i, (num, title, sub) in enumerate(steps):
        col = i % 4
        row = i // 4
        bx = 0.65 + col * 3.02
        by = y + 0.25 + row * 1.85
        fill = GREEN_BG if i in (2, 7) else WHITE
        rect(s, bx, by, 2.78, 1.35, fill=fill, line=LINE, radius=0.08)
        text(s, bx + 0.18, by + 0.16, 0.40, 0.28, num, size=13, color=GREEN,
             bold=True)
        text(s, bx + 0.62, by + 0.14, 2.0, 0.30, title, size=12, color=INK,
             bold=True)
        text(s, bx + 0.18, by + 0.58, 2.45, 0.62, sub, size=9.5, color=MUTED,
             spacing=1.05)
        if i < 7:
            if col < 3:
                arrow(s, bx + 2.80, by + 0.68, bx + 3.02, by + 0.68)
            else:
                arrow(s, bx + 1.39, by + 1.37, 2.04, by + 1.85)
    callout(s, 0.65, y + 4.10, 12.03, 1.10, "If any step raises an error",
            "Django rolls back to before BEGIN. No order, no stock change, no "
            "cart deletion. The customer can fix the problem and retry.",
            tone="amber")
    footer(s, "09", len(prs.slides))
    notes(s, "Walk the eight boxes. Emphasise that BEGIN and COMMIT are not "
             "separate Python steps; the `with` block is the boundary. If an "
             "exception escapes the block, rollback is automatic. Ask: why is "
             "clearing the cart inside the block? Because an order and an "
             "untouched cart would let the customer order twice.")

    code_slide(
        prs, "09", "Order history and detail - scoped to the user",
        "store/views.py",
        "@login_required\n"
        "def order_history(request):\n"
        "    orders = (Order.objects\n"
        "              .filter(user=request.user)\n"
        "              .prefetch_related(\"items\"))\n"
        "    return render(request, \"store/order_history.html\",\n"
        "                  {\"orders\": orders})\n\n"
        "@login_required\n"
        "def order_detail(request, pk):\n"
        "    order = get_object_or_404(\n"
        "        Order.objects.prefetch_related(\"items\"),\n"
        "        pk=pk,\n"
        "        user=request.user,\n"
        "    )\n"
        "    return render(request, \"store/order_detail.html\",\n"
        "                  {\"order\": order})",
        [
            "`filter(user=request.user)` hides other people's orders.",
            "`user=request.user` in the detail lookup blocks ID guessing.",
            "`prefetch_related` avoids a query per order item.",
            "A wrong or foreign ID returns 404, not someone else's data.",
        ],
        why="Order history contains addresses and phone numbers. Leaking it is a "
            "serious privacy bug.",
        mistake="`get_object_or_404(Order, pk=pk)` with no user filter. Anyone "
                "can read any order by changing the number.",
        note="Log in as demo and open /orders/. Then change the URL to an order "
             "that belongs to another user. You get 404. Ask: why not 403? "
             "Because 403 confirms the order exists. This is the same ownership "
             "pattern as the cart.",
    )

    code_slide(
        prs, "09", "The success page uses the order number",
        "store/views.py",
        "@login_required\n"
        "def order_success(request, order_number):\n"
        "    order = get_object_or_404(\n"
        "        Order,\n"
        "        order_number=order_number,\n"
        "        user=request.user,\n"
        "    )\n"
        "    return render(\n"
        "        request,\n"
        "        \"store/order_success.html\",\n"
        "        {\"order\": order},\n"
        "    )",
        [
            "The redirect uses the public order number, not the PK.",
            "The lookup still checks the owner.",
            "The page shows the reference and a summary.",
            "Refreshing the page is safe - it is a GET.",
        ],
        why="The customer needs a reference they can read over the phone: "
            "ORD-1CB4FD24, not database row 17.",
        mistake="Passing the Order object in the session and rendering it. A "
                "bookmark or refresh then breaks.",
        note="Complete a real checkout and show the success URL. Copy it into a "
             "new tab - it still works because it is a GET with an order number. "
             "Ask: why is the success page not the checkout POST response? "
             "Because refreshing a POST would re-order.",
    )

    two_col_cards(
        prs, "09", "Snapshot vs live data",
        ("ORDER ITEM", "What the customer bought",
         ["product_name copied", "price copied", "quantity copied",
          "line_total uses copied price", "Survives product edits",
          "Read-only in admin"]),
        ("PRODUCT", "What the shop sells today",
         ["name can change", "price can change", "stock changes",
          "can be hidden or deleted", "live catalogue data",
          "never used to rewrite history"]),
        subtitle="When the two disagree, the order must win.",
        note="Rename a product after placing an order and show the old order still "
             "shows the old name. Then delete the product and show the order item "
             "still renders because product is SET_NULL and the name is copied. "
             "Ask: why keep both the FK and the copy? The FK is for analytics; "
             "the copy is for history.",
    )

    table_slide(
        prs, "09", "Edge cases to test before calling checkout done",
        ["Scenario", "Expected behaviour"],
        [
            ["Empty cart", "Redirect to shop with an info message"],
            ["Out-of-stock item in cart", "Block checkout, send back to cart"],
            ["Quantity > stock", "Block before creating the order"],
            ["Double-click Pay", "Two orders? Test it; disable button or accept"],
            ["Refresh success page", "Same order, no duplicate"],
            ["Change order URL to another user", "404, no data leak"],
            ["Product deleted after order", "Order history still readable"],
            ["Cancelled order in revenue", "Excluded from the dashboard total"],
        ],
        widths=[5.6, 6.4],
        subtitle="A feature is not done when the happy path works.",
        note="Pick two and test them live. The double-click case is worth "
             "discussing: the browser may send two POSTs. A production shop uses "
             "an idempotency key or disables the button. For now, know the risk. "
             "Ask: which edge case is a security issue? The URL change - IDOR.",
    )

    screenshot_slide(
        prs, "09", "Checkpoint - buy something end to end",
        "http://127.0.0.1:8000/checkout/",
        "Shipping form + summary, then success and order history.",
        [
            "Add two products to the cart.",
            "Checkout with a full address.",
            "Confirm the order number appears.",
            "Open My orders and the detail page.",
            "Check stock decreased in admin.",
            "Check the cart is empty.",
        ],
        note="This is the mid-course exam. If this works, the core of the shop is "
             "done. Walk through it as a customer, then as the owner in admin. "
             "Ask interns to note the order number, then find that order in "
             "admin and change its status to Packed.",
    )


# ---------------------------------------------------------------------------
# Module 10 - Dashboard, seed, tests
# ---------------------------------------------------------------------------
def module_10(prs):
    section(prs, "10", "Dashboard, seed, tests",
            "Give the owner a five-second health check, make the classroom "
            "repeatable, and prove the flow still works.", "Days 24-27", "10")

    two_col_cards(
        prs, "10", "Django admin vs the custom dashboard",
        ("DJANGO ADMIN", "/admin/ - manage records",
         ["Built into Django", "Add/edit/delete products", "Manage orders and status",
          "Users, permissions, groups", "Configuration in admin.py",
          "Not customer-facing"]),
        ("CUSTOM DASHBOARD", "/dashboard/ - read the shop",
         ["Written by us", "KPIs and revenue", "Low-stock list",
          "Recent orders", "Staff-only view", "Links into the admin for edits"]),
        subtitle="Admin is the workshop. The dashboard is the cockpit.",
        note="Interns often ask why both exist. The admin is generic CRUD; the "
             "dashboard answers a specific question. Ask: where would you add a "
             "“revenue this month” chart? The dashboard view and template. Where "
             "would you edit a product's price? The admin.",
    )

    screenshot_slide(
        prs, "10", "The staff dashboard",
        "http://127.0.0.1:8000/dashboard/",
        "Four KPIs, recent orders, low stock, quick links.",
        [
            "Log in as admin / Admin@123.",
            "Open the user menu → Admin dashboard.",
            "Check the four KPI cards.",
            "Open a recent order.",
            "Find a product with stock ≤ 5.",
            "Log in as demo → expect 403.",
        ],
        note="Show the dashboard as the owner. Then log out and log in as demo, "
             "open /dashboard/, and show the 403. Ask: what makes this page "
             "different from the Django admin? It is opinionated and read-only. "
             "The owner sees what matters, not every table.",
    )

    code_slide(
        prs, "10", "seed_products - one command, full shop",
        "store/management/commands/seed_products.py",
        "class Command(BaseCommand):\n"
        "    help = \"Create demo categories, products and users.\"\n\n"
        "    def handle(self, *args, **options):\n"
        "        categories = {}\n"
        "        for name in CATEGORIES:\n"
        "            category, _ = Category.objects.get_or_create(\n"
        "                name=name)\n"
        "            categories[name] = category\n\n"
        "        for item in PRODUCTS:\n"
        "            Product.objects.update_or_create(\n"
        "                slug=item[\"slug\"],\n"
        "                defaults={\n"
        "                    \"category\": categories[item[\"category\"]],\n"
        "                    \"name\": item[\"name\"],\n"
        "                    \"price\": Decimal(item[\"price\"]),\n"
        "                    \"stock\": item[\"stock\"],\n"
        "                    \"image_url\": item[\"image\"],\n"
        "                },\n"
        "            )",
        [
            "`get_or_create` prevents duplicate categories.",
            "`update_or_create` makes the seed re-runnable.",
            "Images use Unsplash URLs, so no files needed.",
            "Users are created with `set_password`.",
        ],
        why="Every intern starts from the same shop. No “it works on my machine” "
            "because of different data.",
        mistake="Using `create()` in a seed and running it twice, producing "
                "duplicate products and confusing totals.",
        note="Run the seed twice and show the product count stays at 10. Show "
             "the credentials output. Ask: why key the product on slug? It is "
             "unique and stable. What would happen with `create()` twice? "
             "Duplicates, because name is not unique.",
    )

    table_slide(
        prs, "10", "The seven tests and what they prove",
        ["Test", "What it proves"],
        [
            ["test_home_page_loads", "The home view renders and shows products"],
            ["test_product_list_and_search", "Search filters the catalogue"],
            ["test_product_detail_loads", "Slug lookup and detail template work"],
            ["test_register_and_login", "Users are created and can authenticate"],
            ["test_add_to_cart_requires_login", "Guests are redirected to login"],
            ["test_full_checkout_flow", "Cart → order → stock → totals → history"],
            ["test_dashboard_is_staff_only", "Customers get 403, staff get 200"],
        ],
        widths=[4.6, 7.4],
        subtitle="`python manage.py test` runs all seven in a throwaway database.",
        note="Tests are not extra credit; they are a safety net. Show that the "
             "test database is separate - the real verdia_db is untouched. Ask: "
             "which test would catch a broken shipping rule? The full checkout "
             "flow, because it asserts ₹2,100. That is why the assertion uses "
             "real numbers.",
    )

    code_slide(
        prs, "10", "A test is just Python",
        "store/tests.py",
        "class ShopFlowTests(TestCase):\n"
        "    def setUp(self):\n"
        "        self.category = Category.objects.create(name=\"Electronics\")\n"
        "        self.product = Product.objects.create(\n"
        "            category=self.category, name=\"Test Headphones\",\n"
        "            description=\"...\", price=Decimal(\"1000.00\"),\n"
        "            compare_at_price=Decimal(\"1200.00\"), stock=10)\n"
        "        self.customer = User.objects.create_user(\n"
        "            username=\"customer\", password=\"TestPass@123\")\n\n"
        "    def test_full_checkout_flow(self):\n"
        "        self.client.login(username=\"customer\",\n"
        "                          password=\"TestPass@123\")\n"
        "        self.client.post(reverse(\"add_to_cart\",\n"
        "                         args=[self.product.id]), {\"quantity\": 2})\n"
        "        self.client.post(reverse(\"checkout\"), {...})\n"
        "        order = Order.objects.get()\n"
        "        self.assertEqual(order.total, Decimal(\"2100.00\"))",
        [
            "`setUp` runs before every test method.",
            "`self.client` is a fake browser.",
            "`reverse` avoids hard-coded URLs.",
            "Assertions lock in the business rules.",
        ],
        why="A test documents the expected behaviour and catches regressions "
            "when you refactor.",
        mistake="Writing tests that depend on each other. Each test must start "
                "from a clean database.",
        note="Run one test with `python manage.py test store.tests."
             "ShopFlowTests.test_full_checkout_flow`. Show the dots and the time. "
             "Ask: what does TestCase do to the database? Wraps each test in a "
             "transaction and rolls it back. That is why tests never pollute "
             "your demo data.",
    )

    bullets_slide(
        prs, "10", "Run the tests like a professional",
        [
            "Run all: `python manage.py test`",
            "Run one class: `python manage.py test store.tests.ShopFlowTests`",
            "Run one method: append `.test_full_checkout_flow`",
            "Read the first failure, not the last line.",
            "A red test is information, not an insult.",
            "Fix the code, rerun until green.",
            "Run tests before every commit.",
        ],
        subtitle="The test suite is the cheapest code review you will ever get.",
        tone="ink",
        note="Show a deliberate failure: change the tax rate and run the test. "
             "Read the assertion error together. Then revert. Ask: why is the "
             "failure message useful? It shows expected vs actual. This teaches "
             "them to read tracebacks from the top, not to panic.",
    )

    table_slide(
        prs, "10", "Manual QA checklist before the demo",
        ["Area", "Check"],
        [
            ["Home", "Hero, categories, 8 featured products, no broken images"],
            ["Shop", "Search, category filter, sort, pagination"],
            ["Detail", "Price, discount, stock, add to cart, related products"],
            ["Auth", "Register, login by email, logout, protected redirect"],
            ["Cart", "Update, remove, totals, empty state, stock cap"],
            ["Checkout", "Validation, order created, stock reduced, cart cleared"],
            ["Orders", "History, detail, 404 for another user's order"],
            ["Owner", "Admin product CRUD, dashboard KPIs, 403 for customers"],
        ],
        widths=[2.6, 9.4],
        subtitle="Eight areas. Ten minutes. Do it before every class demo.",
        note="Make this a ritual for the final week. Split the class into pairs "
             "and assign two areas each. They report pass/fail with a screenshot. "
             "It teaches them to test like a team, not just click until "
             "something breaks.",
    )


# ---------------------------------------------------------------------------
# Module 11 - Polish and next steps
# ---------------------------------------------------------------------------
def module_11(prs):
    section(prs, "11", "Polish and next steps",
            "The difference between “it works” and “it feels finished”, then "
            "where to take the project after Day 30.", "Days 28-30", "11")

    cards_slide(
        prs, "11", "The polish pass that makes it feel real",
        [
            ("FEEDBACK", "Messages",
             "Success, warning and error alerts after every action. Already "
             "wired through MESSAGE_TAGS."),
            ("EMPTY STATES", "No data yet",
             "A friendly sentence and a button when the cart, catalogue or "
             "orders are empty."),
            ("MOBILE", "Thumb-first",
             "Two cards per row on phones, a collapsible navbar, inputs large "
             "enough to tap."),
            ("404", "Missing pages",
             "A custom 404 template that keeps the navbar so users can recover."),
            ("IMAGES", "Fallbacks",
             "get_image_url() already falls back to a placeholder. Test with a "
             "missing image."),
            ("COPY", "Human words",
             "“Your cart is empty” beats “No objects found”. Write for the "
             "customer, not the database."),
        ],
        subtitle="None of these are features. All of them change how the shop feels.",
        cols=3,
        note="Show the cart empty state and a 404. Then resize to phone width. "
             "Ask: which polish item is most visible to a customer? Probably the "
             "empty states and messages, because they appear exactly when the "
             "user is confused.",
    )

    table_slide(
        prs, "11", "Production security checklist",
        ["Item", "Action"],
        [
            ["DEBUG", "Set False; never show tracebacks to users"],
            ["SECRET_KEY", "Load from an environment variable"],
            ["ALLOWED_HOSTS", "Set the real domain"],
            ["HTTPS", "Redirect HTTP, set secure cookies"],
            ["Static files", "Run collectstatic; serve via Nginx or CDN"],
            ["Media files", "Serve from Nginx or object storage"],
            ["Database", "Use managed PostgreSQL; verify backups"],
            ["Dependencies", "Pin versions; update deliberately"],
            ["Admin", "Strong passwords, staff-only, consider 2FA"],
            ["Logs", "Capture errors; never log passwords"],
        ],
        widths=[3.0, 9.0],
        subtitle="Not needed for the class demo. Needed the day it goes online.",
        note="Be clear: the class project is not production-ready. That is fine. "
             "These are the first ten things to fix. Ask: which one is the most "
             "dangerous to forget? DEBUG=True, because error pages leak code, "
             "settings and sometimes data.",
    )

    cards_slide(
        prs, "11", "Where to take Verdia next",
        [
            ("MONEY", "Coupons and discounts",
             "A Coupon model, validation in checkout, and a discount line on "
             "the order."),
            ("TRUST", "Reviews and ratings",
             "Review model with a unique user/product constraint, average "
             "rating on the card."),
            ("PAYMENTS", "Razorpay / Stripe",
             "Never store card numbers. Use a hosted checkout and a webhook."),
            ("GROWTH", "Wishlist and email",
             "Save for later, abandoned-cart email, order confirmation email."),
            ("OPS", "Order tracking",
             "Status timeline, tracking number, customer notifications."),
            ("SCALE", "PostgreSQL + cache",
             "Same models, better database, Redis for hot pages."),
        ],
        subtitle="Pick one. Build it in the same style: model → view → template → test.",
        cols=3,
        note="Do not let the list overwhelm them. Choose one feature and sketch "
             "its model, view, template and test on the board. That proves the "
             "pattern transfers. Ask: which feature would you build first for a "
             "real shop? Usually order confirmation email or payments.",
    )

    # Final demo script
    s = new(prs)
    y = header(s, "11", "The final demo - tell a story",
               "Seven minutes, two users, one complete purchase.")
    steps = [
        ("1", "Owner", "Log in as admin. Add a product with a photo and stock."),
        ("2", "Owner", "Open /dashboard/ and show the KPI cards."),
        ("3", "Customer", "Register a new account, or log in as demo."),
        ("4", "Customer", "Search, filter, open the product, add two to cart."),
        ("5", "Customer", "Update quantity, show the totals and free shipping."),
        ("6", "Customer", "Checkout, place the order, note the order number."),
        ("7", "Owner", "Find the order in admin, change status to Packed."),
        ("8", "Customer", "Open My orders, show the snapshot and status."),
    ]
    for i, (num, who, what) in enumerate(steps):
        yy = y + 0.12 + i * 0.52
        col = AMBER if who == "Owner" else GREEN
        rect(s, 0.65, yy, 0.44, 0.42, fill=col, line=None, radius=0.5)
        text(s, 0.65, yy + 0.09, 0.44, 0.24, num, size=11, color=INK, bold=True,
             align=PP_ALIGN.CENTER)
        text(s, 1.28, yy + 0.02, 1.55, 0.28, who, size=10, color=col, bold=True)
        text(s, 2.95, yy + 0.02, 9.6, 0.30, what, size=12, color=INK)
    callout(s, 0.65, y + 4.37, 12.03, 0.68, "The one sentence to end on",
            "“The owner added a product; the customer found it, bought it, and "
            "the owner fulfilled it - all without touching code.”", tone="amber")
    footer(s, "11", len(prs.slides))
    notes(s, "This is the assessment script. Give each intern seven minutes. "
             "They must narrate, not just click. The story proves they understand "
             "both sides of the shop. Ask the audience to watch for the order "
             "number and the stock change - those are the two moments that show "
             "the database actually changed.")

    table_slide(
        prs, "11", "30-day map: module → days → output",
        ["Module", "Days", "What exists at the end"],
        [
            ["00 Setup", "1", "Running project, rocket page"],
            ["01 Mental model", "2", "URL → view → model → template understood"],
            ["02 Anatomy", "2-3", "Every folder and file explained"],
            ["03 Settings", "3", "Apps, templates, static, database, rules wired"],
            ["04 Models + admin", "4-6", "5 tables, migrations, product manager"],
            ["05 URLs + views", "7-8", "Home, list, detail, dashboard"],
            ["06 Templates", "9-12", "Shared layout, 3 styled storefront pages"],
            ["07 Accounts", "13-14", "Register, login, protected pages"],
            ["08 Cart", "15-18", "Add, update, remove, exact totals"],
            ["09 Checkout", "19-23", "Orders, stock, history, success"],
            ["10 Dashboard + tests", "24-27", "KPIs, seed command, 7 green tests"],
            ["11 Polish", "28-30", "Messages, mobile, 404, final demo"],
        ],
        widths=[3.1, 1.6, 7.3],
        subtitle="Modules 00-11 are the 30 days. Modules 12-13 are reference playbooks.",
        note="Use this as the course contract. Each row has a visible output, so "
             "progress is measurable. Ask interns to keep a screenshot per row - "
             "by Day 30 they have a portfolio. Modules 12 and 13 are the command "
             "and build-order references to keep open during labs. The final row "
             "is not optional; polish is what makes the demo convincing.",
    )


# ---------------------------------------------------------------------------
# Appendix and closing
# ---------------------------------------------------------------------------
def appendix(prs):
    section(prs, "A", "Appendix",
            "Cheat sheets, glossary, common errors, homework and a revision "
            "checklist. Keep this section open during labs.", "Reference", "A")

    table_slide(
        prs, "A", "Command cheat sheet",
        ["Command", "What it does"],
        [
            ["python -m venv .venv", "Create a virtual environment"],
            [".venv\\Scripts\\Activate.ps1", "Activate it (Windows PowerShell)"],
            ["pip install -r requirements.txt", "Install the project packages"],
            ["python manage.py runserver", "Start the development server"],
            ["python manage.py makemigrations", "Write a migration from models"],
            ["python manage.py migrate", "Apply migrations to the database"],
            ["python manage.py createsuperuser", "Create an admin account"],
            ["python manage.py seed_products", "Load the demo shop"],
            ["python manage.py test", "Run the seven tests"],
            ["powershell -File scripts\\start_postgres.ps1", "Start the local PostgreSQL server"],
            ["psql -U verdia_user -h 127.0.0.1 -p 5433 -d verdia_db", "Open the PostgreSQL shell"],
            ["python manage.py shell", "Open a Python shell with Django loaded"],
            ["python manage.py collectstatic", "Gather static files for production"],
        ],
        widths=[5.6, 6.4],
        subtitle="Quick reference. Full command walkthrough: Module 12.",
        note="Ask interns to create a personal cheat sheet with only the commands "
             "they used this week. Repetition builds memory. The three they will "
             "type most: runserver, makemigrations, migrate. If they need the "
             "purpose, order or success signal for a command, open Module 12.",
    )

    table_slide(
        prs, "A", "Glossary - part 1",
        ["Term", "Meaning"],
        [
            ["Project", "The whole site: settings + root URLs. Here: config/."],
            ["App", "A feature module. Here: store/."],
            ["Model", "Python class that describes a database table."],
            ["ORM", "Translates Python objects to SQL and back."],
            ["Migration", "A recorded database change; applied by migrate."],
            ["QuerySet", "A lazy database query; evaluated when used."],
            ["View", "Function that receives a request and returns a response."],
            ["URL pattern", "A rule mapping a path to a view."],
            ["Template", "HTML with variables and tags."],
            ["Context", "The data dictionary passed to a template."],
            ["Slug", "URL-friendly string: Home & Living → home-living."],
            ["PK / FK", "Primary key / foreign key."],
        ],
        widths=[2.6, 9.4],
        subtitle="If a word is unfamiliar, stop and look it up here.",
        note="Do not read the table. Pick three terms and ask for a definition "
             "from the class. The most confused are usually QuerySet and context. "
             "Explain QuerySet laziness with a shopping list: writing the list "
             "does not buy the items; iterating does.",
    )

    table_slide(
        prs, "A", "Glossary - part 2",
        ["Term", "Meaning"],
        [
            ["Static file", "A file we write: CSS, JS, logo."],
            ["Media file", "A user upload: product photo."],
            ["CSRF", "Cross-Site Request Forgery; blocked by a token in forms."],
            ["Session", "Server-side login state referenced by a cookie."],
            ["Hash", "One-way password transformation; never decrypted."],
            ["DecimalField", "Exact decimal type, required for money."],
            ["Transaction", "All-or-nothing group of database writes."],
            ["Atomic", "A block that commits completely or rolls back."],
            ["Prefetch", "Fetch related rows in fewer queries."],
            ["Idempotent", "Safe to run twice with the same result."],
            ["Soft delete", "Hide with is_active instead of deleting."],
            ["Snapshot", "Copied data frozen at order time."],
        ],
        widths=[2.6, 9.4],
        subtitle="Part 2: the words that appear in code reviews.",
        note="Link each term to a file: CSRF to base.html, transaction to "
             "checkout, prefetch to order_history, snapshot to OrderItem. Ask "
             "interns to name the file where each concept lives. That is the "
             "real test of understanding.",
    )

    table_slide(
        prs, "A", "Common errors and what they mean",
        ["Error", "Cause", "Fix"],
        [
            ["No module named 'django'", "venv not active", "Activate .venv, reinstall"],
            ["relation \"store_product\" does not exist", "Migrations not applied", "python manage.py migrate"],
            ["connection refused (5433)", "PostgreSQL is not running", "scripts\\start_postgres.ps1"],
            ["TemplateDoesNotExist", "Wrong folder or DIRS", "templates/store/ + check DIRS"],
            ["NoReverseMatch: 'home'", "URL name missing/typo", "Check name= in urls.py"],
            ["Page not found (404)", "Inactive product or wrong slug", "Check is_active and URL"],
            ["CSRF verification failed", "Missing token in form", "Add {% csrf_token %}"],
            ["403 Forbidden on dashboard", "Not staff", "Use an is_staff account"],
            ["Image not showing", "Wrong media path or URL", "Check MEDIA_ROOT and image_url"],
            ["Port 8000 already in use", "Another server", "Stop it or use 8001"],
            ["IndentationError", "Mixed tabs/spaces", "Use 4 spaces, format on save"],
        ],
        widths=[4.2, 3.6, 4.2],
        subtitle="Read the LAST line of the traceback first.",
        note="This table will save hours. Teach them to read a traceback from the "
             "bottom: the final line names the error and file. Then look up. Ask: "
             "which error is actually a feature? 403 on the dashboard - it proves "
             "the permission check works.",
    )

    table_slide(
        prs, "A", "Homework and assessment rubric",
        ["Week", "Deliverable", "Marks"],
        [
            ["Week 1", "Running project + admin product + home page", "10"],
            ["Week 2", "Shop, search, detail, auth screens", "15"],
            ["Week 3", "Cart with correct totals + edge cases", "20"],
            ["Week 4", "Checkout, order history, stock reduction", "25"],
            ["Week 4", "Staff dashboard + 7 passing tests", "15"],
            ["Day 30", "7-minute demo + explain one file", "15"],
        ],
        widths=[2.2, 7.6, 2.2],
        subtitle="Marks are for working output in the browser, not copied code.",
        note="The final 15 marks include explaining one file at random. That "
             "prevents copy-paste without understanding. Ask: “open views.py and "
             "explain checkout to me.” If they can, they learned the course. If "
             "not, the marks reflect it honestly.",
    )

    cards_slide(
        prs, "A", "Try it yourself - six exercises",
        [
            ("EASY", "Change the shop rules",
             "Set free shipping to ₹1,499 and tax to 12%. Update settings only. "
             "Verify cart and checkout agree."),
            ("EASY", "Add a category",
             "Create “Stationery” in admin, add two products, check the navbar "
             "and category filter."),
            ("MEDIUM", "Sort by name",
             "Add a sort dropdown on the product list. Whitelist the values in "
             "the view."),
            ("MEDIUM", "Custom 404",
             "Add templates/404.html extending base.html. Trigger it with a bad "
             "slug."),
            ("HARD", "Order confirmation email",
             "Send an email after checkout using Django's console email backend."),
            ("HARD", "Product reviews",
             "Review model, unique user/product constraint, average on the card, "
             "form on the detail page."),
        ],
        subtitle="Do not start a new feature until the current one has a test.",
        cols=3,
        note="Assign one exercise per pair. The hard ones are stretch goals for "
             "fast interns, not required. Ask them to write the model, view, "
             "template and test in that order - the same pattern as the course.",
    )

    # Revision checklist
    s = new(prs)
    y = header(s, "A", "File-by-file revision checklist",
               "Can you explain what each file does without opening it?")
    left = [
        "manage.py - command entry point",
        "config/settings.py - apps, templates, DB, rules",
        "config/urls.py - root dispatcher",
        "store/models.py - 5 tables",
        "store/views.py - 16 functions",
        "store/urls.py - 18 patterns",
        "store/forms.py - register, login, checkout",
        "store/admin.py - owner screens",
        "store/context_processors.py - cart + nav",
        "store/tests.py - 7 checks",
    ]
    right = [
        "store/migrations/ - schema history",
        "management/commands/seed_products.py - demo data",
        "templates/base.html - shell",
        "templates/store/home.html - landing",
        "templates/store/product_list.html - catalogue",
        "templates/store/product_detail.html - product",
        "templates/store/cart.html - cart",
        "templates/store/checkout.html - address",
        "templates/store/dashboard.html - KPIs",
        "static/css/style.css - Verdia look",
    ]
    for col, items in enumerate((left, right)):
        bx = 0.65 + col * 6.15
        rect(s, bx, y, 5.90, 5.55, fill=WHITE, line=LINE, radius=0.06)
        bullets(s, bx + 0.28, y + 0.28, 5.35, 5.05, items, size=11.8, gap=8)
    footer(s, "A", len(prs.slides))
    notes(s, "Use this as a viva. Point at a random file and ask what it does and "
             "what breaks if it disappears. The answer should mention the other "
             "files that depend on it. That is systems thinking, which matters "
             "more than memorising syntax.")

    # Closing
    s = new(prs, PAPER)
    rect(s, 8.10, 0, 5.25, 7.5, fill=SAND, line=None, radius=0.0)
    text(s, 0.72, 0.80, 6.5, 0.28, "DAY 30  ·  YOU BUILT A SHOP", size=10.5,
         color=MUTED, bold=True)
    text(s, 0.70, 1.30, 7.2, 1.5, "It works.\nYou understand why.", size=40,
         color=INK, bold=True, spacing=0.98)
    text(s, 0.75, 3.15, 6.6, 1.0,
         "Catalogue, accounts, cart, checkout, orders and a staff dashboard.\n"
         "One Django project, one app, every line explained.",
         size=13.5, color=MUTED, spacing=1.25)
    bullets(s, 0.78, 4.45, 6.4, 1.7, [
        "Re-run the tests: python manage.py test",
        "Seed a fresh shop: python manage.py seed_products",
        "Pick one next feature and build it the same way",
    ], size=12.5, gap=7)
    text(s, 0.75, 6.45, 6.8, 0.3,
         "Admin: admin / Admin@123     Customer: demo / Demo@12345",
         size=10, color=MUTED)
    rect(s, 8.75, 1.55, 3.95, 3.95, fill=WHITE, line=LINE, radius=0.08)
    rect(s, 8.75, 1.55, 3.95, 0.36, fill=INK, line=None, radius=0.08)
    text(s, 9.00, 1.65, 3.4, 0.22, "VERDIA", size=10, color=PAPER, bold=True)
    text(s, 9.00, 2.15, 3.45, 0.9, "Thoughtful things\nfor everyday life.",
         size=22, color=INK, bold=True, spacing=0.95)
    rect(s, 9.00, 3.35, 1.35, 0.34, fill=AMBER, line=None, radius=0.5)
    text(s, 9.10, 3.41, 1.15, 0.22, "SHOP NOW", size=7.5, color=INK, bold=True)
    text(s, 9.00, 4.15, 3.45, 1.0,
         "Your turn: add a feature,\nwrite a test, ship it.",
         size=11.5, color=MUTED, spacing=1.2)
    text(s, 8.80, 6.35, 3.9, 0.3, "Verdia Django Course  ·  30 days",
         size=9, color=MUTED, align=PP_ALIGN.RIGHT)
    notes(s, "End with the demo, not the slides. Congratulate them on a real "
             "application: authentication, a database, money, permissions and "
             "tests. Remind them that the pattern - model, view, template, test - "
             "works for any feature they build next. Ask each intern to name one "
             "thing they can now explain that they could not on Day 1.")
