from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('home/', views.home, name='home'),
    path('logout/', views.logout_view, name='logout'),
    path('about/', views.about_view, name='about'),
    path('follow/', views.follow_view, name='follow'),
    path('founders/', views.founders_view, name='founders'),
    path('contact/', views.contact_view, name='contact'),
    path('validate_email/', views.validate_email_view, name='validate_email'),
    path('heartbeat/', views.heartbeat, name='heartbeat'),
    path('games/', include('games.urls')),
]