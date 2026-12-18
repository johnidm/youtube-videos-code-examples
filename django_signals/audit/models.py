from django.db import models
 
 
class AuditLog(models.Model):
    class Action(models.TextChoices):
        CREATED = "created"
        UPDATED = "updated"
        DELETED = "deleted"
 
    model = models.CharField(max_length=100)
    object_id = models.CharField(max_length=50)
    action = models.CharField(max_length=10, choices=Action)
    changes = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
 
    class Meta:
        ordering = ["id"]
 
    def __str__(self):
        return f"{self.action} {self.model}#{self.object_id}"