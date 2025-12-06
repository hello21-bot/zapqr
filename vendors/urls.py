from django.urls import path
from . import views

app_name = 'vendors'

urlpatterns = [
    path('', views.vendor_signup, name='vendor_signup'),
    path('thank-you/', views.vendor_thankyou, name='vendor_thankyou'), 
    path('login/', views.vendor_login, name='vendor_login'),
    
]

