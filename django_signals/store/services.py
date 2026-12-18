from django.core.cache import cache

from .models import Product

ACTIVE_PRODUCTS_KEY = "store:active-products"


def active_products():
    products = cache.get(ACTIVE_PRODUCTS_KEY)
    if products is None:
        products = list(
            Product.objects.filter(is_active=True)
            .order_by("name")
            .values("id", "name", "price")
        )
        cache.set(ACTIVE_PRODUCTS_KEY, products, timeout=300)
    return products
