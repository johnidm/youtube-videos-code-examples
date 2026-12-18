from django.db import connection
from django.test.utils import CaptureQueriesContext

from store.models import Product
from store.services import active_products


def call(label):
    with CaptureQueriesContext(connection) as ctx:
        names = [p["name"] for p in active_products()]
    print(f"{label:<22} queries={len(ctx)} -> {names}")


mug = Product.objects.create(name="Mug", price="9.90", stock=10)
call("first call")
call("second call")

Product.objects.create(name="Notebook", price="4.50", stock=25)
call("after create")
call("and again")

mug.is_active = False
mug.save()
call("after deactivating Mug")

Product.objects.get(name="Notebook").delete()
call("after deleting Notebook")
