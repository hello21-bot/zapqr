from django.db import models
from datetime import timedelta


class User(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15, blank=True, null=True)
    age = models.IntegerField(blank=True, null=True)
    gender = models.CharField(max_length=10, blank=True, null=True)
    email = models.EmailField(unique=True)
    signup_date = models.DateTimeField(auto_now_add=True)
    total_time_spent = models.DurationField(default=timedelta())
    last_login = models.DateTimeField(blank=True, null=True)
    lifetime_points = models.PositiveBigIntegerField(default=0)

    def __str__(self):
        return self.name or self.email


class UserSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")

    # snapshot data (at login time)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    age = models.IntegerField(blank=True, null=True)
    gender = models.CharField(max_length=10, blank=True, null=True)
    location = models.CharField(max_length=100)

    # session tracking
    session_start = models.DateTimeField(auto_now_add=True)
    session_end = models.DateTimeField(blank=True, null=True)
    session_duration = models.DurationField(default=timedelta())
    last_heartbeat = models.DateTimeField(blank=True, null=True)

    # session state
    is_active = models.BooleanField(default=True)
    ended_cleanly = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.email} | {self.location} | {self.session_start}"
