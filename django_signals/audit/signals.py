from django.db.models.signals import post_delete, post_save, pre_save

from store.models import Order, Product

from .models import AuditLog

AUDITED_MODELS = [Product, Order]


def snapshot(instance):
    return {
        field.name: str(getattr(instance, field.attname))
        for field in instance._meta.concrete_fields
    }


def remember_old_values(sender, instance, raw=False, **kwargs):
    if raw or instance._state.adding:
        instance._audit_before = None
        return
    row = sender.objects.get(pk=instance.pk)
    instance._audit_before = snapshot(row)


def write_audit_log(sender, instance, created, raw=False, **kwargs):
    if raw:
        return
    after = snapshot(instance)
    if created:
        changes = {name: [None, value] for name, value in after.items()}
        action = AuditLog.Action.CREATED
    else:
        before = instance._audit_before
        changes = {
            name: [before[name], value]
            for name, value in after.items()
            if before[name] != value
        }
        if not changes:
            return
        action = AuditLog.Action.UPDATED
    AuditLog.objects.create(
        model=sender.__name__,
        object_id=instance.pk,
        action=action,
        changes=changes,
    )


def write_delete_log(sender, instance, **kwargs):
    AuditLog.objects.create(
        model=sender.__name__,
        object_id=instance.pk,
        action=AuditLog.Action.DELETED,
        changes={name: [value, None] for name, value in snapshot(instance).items()},
    )


for model in AUDITED_MODELS:
    pre_save.connect(remember_old_values, sender=model, dispatch_uid=f"audit.pre_save.{model.__name__}")
    post_save.connect(write_audit_log, sender=model, dispatch_uid=f"audit.post_save.{model.__name__}")
    post_delete.connect(write_delete_log, sender=model, dispatch_uid=f"audit.post_delete.{model.__name__}")
