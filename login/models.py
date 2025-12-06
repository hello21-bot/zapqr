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
