from django.conf import settings
from django.db import models, transaction
from django.utils import timezone
 
from .events import order_paid
 
 
class Product(models.Model):
    name = models.CharField(max_length=100)
    sku = models.CharField(max_length=20, blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
 
    def __str__(self):
        return self.name
 
 
class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending"
        PAID = "paid"
 
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    total = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status, default=Status.PENDING)
    paid_at = models.DateTimeField(null=True, blank=True)
 
    def __str__(self):
        return f"Order #{self.pk} ({self.status})"
 
    @transaction.atomic
    def mark_paid(self):
        if self.status == self.Status.PAID:
            return
        self.status = self.Status.PAID
        self.paid_at = timezone.now()
        self.save(update_fields=["status", "paid_at"])
        
        order_paid.send(sender=type(self), order=self)