from django.dispatch import Signal
 
# Sent by Order.mark_paid() with the keyword argument: order
order_paid = Signal()