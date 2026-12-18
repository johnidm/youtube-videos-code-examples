from django.db.models.signals import post_save
from django.dispatch import receiver

from store.models import Product


@receiver(post_save, sender=Product)
def say_hello(sender, instance, created, raw, using, update_fields, **kwargs):
    print(f"  [signal] post_save: {instance} created={created} raw={raw} using={using} update_fields={update_fields}")


print("before save()")
product = Product.objects.create(name="Mug", price="9.90")
print("after save()")

product.stock = 5
product.save(update_fields=["stock"])
print("done")
