from django.conf import settings
from django.db.models import Sum

from .models import CartItem, Category


def store_extras(request):
    """Values every template needs: cart badge and shop navigation."""
    cart_count = 0
    if request.user.is_authenticated:
        cart_count = (
            CartItem.objects.filter(user=request.user).aggregate(
                total=Sum("quantity")
            )["total"]
            or 0
        )

    return {
        "cart_count": cart_count,
        "nav_categories": Category.objects.all(),
        "SHIPPING_FEE": settings.SHIPPING_FEE,
        "FREE_SHIPPING_ABOVE": settings.FREE_SHIPPING_ABOVE,
    }
