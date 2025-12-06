from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Vendor

CITIES = [
    "Colaba", "Churchgate", "Marine Lines", "Lower Parel", "Worli", "Dadar",
    "Bandra West", "Bandra East", "Andheri", "Juhu", "Vile Parle", "Santacruz",
    "Kurla", "Ghatkopar", "Powai", "Mulund", "Kandivali", "Borivali",
    "Vashi", "Nerul", "Belapur (CBD)", "Kharghar", "Panvel", "Airoli",
    "Kopar Khairane", "Ghansoli", "Seawoods", "Sanpada", "Ulwe", "Kamothe", "New Panvel"
]

# -----------------------------
# VENDOR SIGNUP
# -----------------------------
def vendor_signup(request):
    if request.method == 'POST':
        owner_name = request.POST.get('owner_name', '').strip()
        owner_email = request.POST.get('owner_email', '').strip().lower()
        owner_phone = request.POST.get('owner_phone', '').strip()
        business_name = request.POST.get('business_name', '').strip()
        business_address_line1 = request.POST.get('business_address_line1', '').strip()
        business_city = request.POST.get('business_city', '').strip()
        business_contact = request.POST.get('business_contact', '').strip()
        partnership_key = request.POST.get('partnership_key', '').strip()

        error = None

        # email validation
        if not owner_email or "@" not in owner_email or "." not in owner_email:
            error = "Please enter a valid Email ID."

        # phone validation (required)
        elif not owner_phone or not owner_phone.isdigit() or len(owner_phone) != 10:
            error = "Please enter a valid 10-digit phone number for the owner."

        # business contact validation (optional)
        elif business_contact and (not business_contact.isdigit() or len(business_contact) != 10):
            error = "Please enter a valid 10-digit phone number for business contact."

        # partnership key (optional but must be 12 chars if filled)
        elif partnership_key and len(partnership_key) != 12:
            error = "Partnership Key must be exactly 12 characters."

        # if validation errors
        if error:
            return render(request, 'vendors/vendor_signup.html', {
                'error': error,
                'cities': CITIES,
                'form': request.POST,
            })

        # check if email exists
        if Vendor.objects.filter(owner_email=owner_email).exists():
            return render(request, 'vendors/vendor_signup.html', {
                'error': "This email is already registered.",
                'cities': CITIES,
                'form': request.POST,
            })

        # create vendor
        Vendor.objects.create(
            owner_name=owner_name,
            owner_email=owner_email,
            owner_phone=owner_phone,
            business_name=business_name,
            business_address_line1=business_address_line1,
            business_city=business_city,
            business_contact=business_contact or None,
            partnership_key=partnership_key
        )

        return redirect('vendors:vendor_thankyou')

    # GET request
    return render(request, 'vendors/vendor_signup.html', {'cities': CITIES})


# -----------------------------
# VENDOR LOGIN
# -----------------------------
def vendor_login(request):
    if request.method == 'POST':
        business_name = request.POST.get('business_name')
        owner_email = request.POST.get('owner_email')
        partnership_key = request.POST.get('partnership_key')

        try:
            vendor = Vendor.objects.get(
                business_name=business_name,
                owner_email=owner_email,
                partnership_key=partnership_key,
            )
            messages.success(request, f"Welcome back, {vendor.owner_name}!")
            return redirect('vendors:vendor_thankyou')

        except Vendor.DoesNotExist:
            messages.error(request, "Invalid credentials! Please try again.")

    return render(request, 'vendors/vendor_login.html')


# -----------------------------
# THANK YOU PAGE
# -----------------------------
def vendor_thankyou(request):
    return render(request, 'vendors/thankyou.html')
