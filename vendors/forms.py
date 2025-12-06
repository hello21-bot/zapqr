# vendors/forms.py
from django import forms
from .models import Vendor

class VendorSignupForm(forms.ModelForm):
    partnership_key = forms.CharField(
        label="Please Enter your Partnership Key",
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter your partnership key'})
    )

    class Meta:
        model = Vendor
        fields = ['name', 'email', 'phone', 'business_name', 'category', 'city', 'partnership_key']
