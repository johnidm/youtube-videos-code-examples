from django.db.models import F
 
from .models import UserProfile
 
 
def award_points(order):
    """One point per whole currency unit. update() with F() is atomic in the database."""
    UserProfile.objects.filter(user=order.customer).update(
        loyalty_points=F("loyalty_points") + int(order.total)
    )