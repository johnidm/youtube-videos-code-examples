from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from store.events import order_paid

from .models import UserProfile
from .service import award_points


@receiver(post_save, sender=settings.AUTH_USER_MODEL, dispatch_uid="accounts.create_profile")
def create_profile(sender, instance, created, raw, **kwargs):
    if raw:
        # loaddata is restoring rows, including the profile row itself
        return
    if created:
        UserProfile.objects.create(user=instance)


@receiver(order_paid, dispatch_uid="accounts.award_loyalty_points")
def award_loyalty_points(sender, order, **kwargs):
    award_points(order)
