from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta

from .models import User, UserSession


@receiver(post_save, sender=User)
def user_created(sender, instance, created, **kwargs):
    if created:
        instance.lifetime_points = 0
        instance.save(update_fields=["lifetime_points"])


@receiver(post_save, sender=UserSession)
def auto_close_stale_sessions(sender, instance, created, **kwargs):
    """
    Automatically close stale sessions if heartbeat has stopped.
    This runs safely whenever a session is updated.
    """

    if not instance.is_active:
        return

    if not instance.last_heartbeat:
        return

    timeout_minutes = 10
    now = timezone.now()

    if instance.last_heartbeat < now - timedelta(minutes=timeout_minutes):
        instance.session_end = instance.last_heartbeat
        instance.is_active = False
        instance.ended_cleanly = False
        instance.save(update_fields=["session_end", "is_active", "ended_cleanly"])
