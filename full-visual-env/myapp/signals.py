from django.db.models.signals import (
    post_save,
    post_delete
)

from django.dispatch import receiver

from django.core.cache import cache

from .models import Task


@receiver(post_save, sender=Task)
def clear_dashboard_cache(
    sender,
    instance,
    **kwargs
):
    cache_key = (
        f"dashboard:v1:{instance.user.uuid}"
    )

    cache.delete(cache_key)


@receiver(post_delete, sender=Task)
def clear_dashboard_cache_delete(
    sender,
    instance,
    **kwargs
):
    cache_key = (
        f"dashboard:v1:{instance.user.uuid}"
    )

    cache.delete(cache_key)