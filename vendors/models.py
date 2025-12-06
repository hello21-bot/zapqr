from django.db import models

class Vendor(models.Model):
    owner_name = models.CharField(max_length=150)
    owner_email = models.EmailField(unique=True)
    owner_phone = models.CharField(max_length=15, blank=True, null=True)
    business_name = models.CharField(max_length=200)
    business_address_line1 = models.CharField(max_length=300)
    business_city = models.CharField(max_length=120)
    business_contact = models.CharField(max_length=15, blank=True, null=True)
    city = models.CharField(max_length=100)
    partnership_key = models.CharField(max_length=12)
    signup_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.business_name} – {self.owner_name}"
