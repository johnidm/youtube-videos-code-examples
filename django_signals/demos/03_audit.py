from decimal import Decimal

from audit.models import AuditLog
from store.models import Product

product = Product.objects.create(name="Mug", price=Decimal("9.90"), stock=10)

product.price = Decimal("12.50")
product.stock = 8
product.save()

product.save()  # nothing changed, so nothing is logged

product_id = product.pk
product.delete()

for log in AuditLog.objects.all():
    print(f"{log.action:<8} {log.model}#{log.object_id}")
    if log.action == "updated":
        for field, (old, new) in log.changes.items():
            print(f"           {field}: {old} -> {new}")
    if log.action == "deleted":
        print(f"           last name: {log.changes['name'][0]}")
