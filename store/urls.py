from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),

    # Catalog
    path("shop/", views.product_list, name="product_list"),
    path(
        "shop/category/<slug:category_slug>/",
        views.product_list,
        name="product_list_by_category",
    ),
    path("product/<slug:slug>/", views.product_detail, name="product_detail"),

    # Cart
    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/update/<int:item_id>/", views.update_cart, name="update_cart"),
    path("cart/remove/<int:item_id>/", views.remove_from_cart, name="remove_from_cart"),

    # Checkout and orders
    path("checkout/", views.checkout, name="checkout"),
    path(
        "order/success/<str:order_number>/",
        views.order_success,
        name="order_success",
    ),
    path("orders/", views.order_history, name="order_history"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),

    # Auth
    path("register/", views.register, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Staff dashboard
    path("dashboard/", views.dashboard, name="dashboard"),
]
