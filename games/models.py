# games/models.py
import logging
from django.db import models
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db.models import F

logger = logging.getLogger(__name__)


class GameResult(models.Model):
    user = models.ForeignKey(
        'login.User',
        on_delete=models.CASCADE,
        related_name='game_results'
    )
    game_name = models.CharField(
        max_length=100,
        default='unknown'
    )
    points_earned = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    metadata = models.JSONField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['game_name', 'created_at']),
        ]

    def __str__(self):
        return f"{self.user} — {self.game_name} — {self.points_earned}pt @ {self.created_at}"


@receiver(post_save, sender=GameResult)
def increment_user_lifetime_points(sender, instance: GameResult, created, **kwargs):
    """
    When a GameResult is created, atomically add its points_earned to the user's
    lifetime_points field on the login.User model.

    We use an F() update to avoid race conditions and then log any exception.
    """
    if not created:
        return

    try:
        # Import here to avoid circular import at module-import time in some setups
        from login.models import User
        User.objects.filter(pk=instance.user_id).update(
            lifetime_points=F('lifetime_points') + instance.points_earned
        )
    except Exception:
        logger.exception("Failed to increment lifetime_points for GameResult id=%s", getattr(instance, 'pk', None))
