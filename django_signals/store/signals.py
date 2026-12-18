from django.core.cache import cache
from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Product
from .services import ACTIVE_PRODUCTS_KEY


@receiver(
    [post_save, post_delete],
    sender=Product,
    dispatch_uid="store.invalidate_product_cache",
)
def invalidate_product_cache(sender, **kwargs):
    # Wait for the commit, otherwise another request could re-fill the cache
    # with the old rows before our transaction is visible.
    transaction.on_commit(lambda: cache.delete(ACTIVE_PRODUCTS_KEY))
