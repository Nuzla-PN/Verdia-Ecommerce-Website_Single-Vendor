from decimal import Decimal

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CheckoutForm, LoginForm, RegisterForm
from .models import CartItem, Category, Order, OrderItem, Product


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def cart_totals(user):
    """Return the cart lines and all money totals for the cart page."""
    items = CartItem.objects.filter(user=user).select_related("product")
    subtotal = sum((item.line_total for item in items), Decimal("0.00"))

    free_shipping_above = Decimal(settings.FREE_SHIPPING_ABOVE)
    shipping = (
        Decimal("0.00")
        if subtotal >= free_shipping_above
        else Decimal(settings.SHIPPING_FEE)
    )
    tax = (subtotal * Decimal(str(settings.TAX_RATE))).quantize(Decimal("0.01"))
    total = subtotal + shipping + tax

    return items, {
        "subtotal": subtotal,
        "shipping": shipping,
        "tax": tax,
        "total": total,
    }


# ---------------------------------------------------------------------------
# Storefront
# ---------------------------------------------------------------------------
def home(request):
    products = Product.objects.filter(is_active=True)[:8]
    categories = Category.objects.all()
    return render(
        request,
        "store/home.html",
        {"products": products, "categories": categories},
    )


def product_list(request, category_slug=None):
    products = Product.objects.filter(is_active=True).select_related("category")
    category = None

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

    return render(
        request,
        "store/product_list.html",
        {
            "page_obj": page_obj,
            "category": category,
            "query": query,
            "sort": sort,
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("category"),
        slug=slug,
        is_active=True,
    )
    related = (
        Product.objects.filter(category=product.category, is_active=True)
        .exclude(pk=product.pk)[:4]
    )
    return render(
        request,
        "store/product_detail.html",
        {"product": product, "related": related},
    )


# ---------------------------------------------------------------------------
# Cart
# ---------------------------------------------------------------------------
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


@login_required
@require_POST
def update_cart(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id, user=request.user)

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1

    if quantity <= 0:
        item.delete()
        messages.info(request, "Item removed from your cart.")
    else:
        item.quantity = min(quantity, item.product.stock)
        item.save(update_fields=["quantity"])
        if quantity > item.product.stock:
            messages.warning(request, f"Only {item.product.stock} left in stock.")

    return redirect("cart")


@login_required
@require_POST
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id, user=request.user)
    item.delete()
    messages.info(request, "Item removed from your cart.")
    return redirect("cart")


# ---------------------------------------------------------------------------
# Checkout and orders
# ---------------------------------------------------------------------------
@login_required
def checkout(request):
    items, totals = cart_totals(request.user)

    if not items:
        messages.info(request, "Your cart is empty. Add a product first.")
        return redirect("product_list")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Check stock one last time before creating the order.
            for item in items:
                if item.quantity > item.product.stock:
                    messages.error(
                        request,
                        f"Not enough stock for {item.product.name}. "
                        "Please update your cart.",
                    )
                    return redirect("cart")

            with transaction.atomic():
                order = Order.objects.create(
                    user=request.user,
                    full_name=form.cleaned_data["full_name"],
                    email=form.cleaned_data["email"],
                    phone=form.cleaned_data["phone"],
                    address=form.cleaned_data["address"],
                    city=form.cleaned_data["city"],
                    state=form.cleaned_data["state"],
                    zip_code=form.cleaned_data["zip_code"],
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
        form = CheckoutForm(
            initial={
                "full_name": request.user.get_full_name() or request.user.username,
                "email": request.user.email,
            }
        )

    return render(
        request,
        "store/checkout.html",
        {"form": form, "items": items, **totals},
    )


@login_required
def order_success(request, order_number):
    order = get_object_or_404(
        Order,
        order_number=order_number,
        user=request.user,
    )
    return render(request, "store/order_success.html", {"order": order})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items")
    return render(request, "store/order_history.html", {"orders": orders})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related("items"),
        pk=pk,
        user=request.user,
    )
    return render(request, "store/order_detail.html", {"order": order})


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------
def register(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome! Your account is ready.")
            return redirect("home")
    else:
        form = RegisterForm()

    return render(request, "store/register.html", {"form": form})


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


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("home")


# ---------------------------------------------------------------------------
# Admin dashboard (staff only)
# ---------------------------------------------------------------------------
@login_required
def dashboard(request):
    if not request.user.is_staff:
        raise PermissionDenied

    total_products = Product.objects.filter(is_active=True).count()
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status="placed").count()
    revenue = (
        Order.objects.exclude(status="cancelled").aggregate(total=Sum("total"))["total"]
        or Decimal("0.00")
    )
    low_stock = Product.objects.filter(is_active=True, stock__lte=5).order_by("stock")[:10]
    recent_orders = Order.objects.all()[:10]

    return render(
        request,
        "store/dashboard.html",
        {
            "total_products": total_products,
            "total_orders": total_orders,
            "pending_orders": pending_orders,
            "revenue": revenue,
            "low_stock": low_stock,
            "recent_orders": recent_orders,
        },
    )



