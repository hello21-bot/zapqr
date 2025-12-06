from django.contrib import admin
from .models import Vendor

@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    # ✅ Display all important vendor signup fields in admin table
    list_display = (
        'owner_name',
        'owner_email',
        'owner_phone',
        'business_name',
        'business_address_line1',
        'business_city',
        'business_contact',
        'city',
        'partnership_key',
        'signup_date',
    )

    # ✅ Sidebar filters (NOT column headers)
    list_filter = ('business_city', 'signup_date')

    # ✅ Allow search by name, email, phone, or business name
    search_fields = (
        'owner_name',
        'owner_email',
        'owner_phone',
        'business_name',
        'business_city',
        'city',
    )

   
    ordering = ('business_city',)

    # Optional: show 25 entries per page
    list_per_page = 25
