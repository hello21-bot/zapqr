from django.contrib import admin
from django.utils import timezone
from datetime import timedelta
from django.contrib.admin import SimpleListFilter
from .models import User
from django.db import models


class NameOrderFilter(SimpleListFilter):
    title = 'Name'
    parameter_name = 'name_order'
    def lookups(self, request, model_admin):
        return (('az', 'A-Z'), ('za', 'Z-A'))
    def queryset(self, request, queryset):
        return queryset

class GenderSimpleFilter(SimpleListFilter):
    title = 'Gender'
    parameter_name = 'gender_filter'
    def lookups(self, request, model_admin):
        return (
            ('Male', 'Male'),
            ('Female', 'Female'),
            ('Other', 'Other'),
        )
    def queryset(self, request, queryset):
        value = self.value()
        if value:
            return queryset.filter(gender__iexact=value)
        return queryset

class SignupDateFilter(SimpleListFilter):
    title = 'Signup Date'
    parameter_name = 'signup_date_filter'
    def lookups(self, request, model_admin):
        return (
            ('oldest', 'Oldest'),
            ('newest', 'Newest'),
            ('today', 'Today'),
            ('7days', 'Past 7 days'),
            ('month', 'This month'),
            ('year', 'This year'),
        )
    def queryset(self, request, queryset):
        value = self.value()
        now = timezone.now()
        if value == 'today':
            return queryset.filter(signup_date__date=now.date())
        if value == '7days':
            since = now - timedelta(days=7)
            return queryset.filter(signup_date__gte=since)
        if value == 'month':
            return queryset.filter(signup_date__year=now.year, signup_date__month=now.month)
        if value == 'year':
            return queryset.filter(signup_date__year=now.year)
        return queryset

class PointsRangeFilter(SimpleListFilter):
    """
    Simple buckets for lifetime points so admin can quickly filter users by point ranges.
    """
    title = 'Points'
    parameter_name = 'points_range'

    def lookups(self, request, model_admin):
        return (
            ('0', '0'),
            ('1-99', '1 - 99'),
            ('100-499', '100 - 499'),
            ('500-999', '500 - 999'),
            ('1000', '1000+'),
        )

    def queryset(self, request, queryset):
        v = self.value()
        if v == '0':
            return queryset.filter(lifetime_points=0)
        if v == '1-99':
            return queryset.filter(lifetime_points__gte=1, lifetime_points__lte=99)
        if v == '100-499':
            return queryset.filter(lifetime_points__gte=100, lifetime_points__lte=499)
        if v == '500-999':
            return queryset.filter(lifetime_points__gte=500, lifetime_points__lte=999)
        if v == '1000':
            return queryset.filter(lifetime_points__gte=1000)
        return queryset

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = (
        'display_name',
        'email',
        'age',
        'gender',
        'phone',
        'display_signup_date',
        'total_time_spent',
        'lifetime_points',  # show lifetime points in list view
    )
    search_fields = ('name', 'email', 'phone')
    list_filter = (NameOrderFilter, GenderSimpleFilter, SignupDateFilter, PointsRangeFilter)
    ordering = ('-signup_date',)

    # admin actions related to points
    actions = ['reset_points', 'award_bonus_points']

    def display_name(self, obj):
        return obj.name
    display_name.short_description = 'Name'
    display_name.admin_order_field = None

    def display_signup_date(self, obj):
        return obj.signup_date.strftime("%Y-%m-%d %H:%M")
    display_signup_date.short_description = 'Signup Date'
    display_signup_date.admin_order_field = None

    def get_ordering(self, request):
        name_order = request.GET.get('name_order')
        signup_filter = request.GET.get('signup_date_filter')
        if name_order == 'az':
            return ('name',)
        if name_order == 'za':
            return ('-name',)
        if signup_filter == 'oldest':
            return ('signup_date',)
        if signup_filter == 'newest':
            return ('-signup_date',)
        return ('-signup_date',)

    def reset_points(self, request, queryset):
        """
        Admin action to reset lifetime_points to 0 for selected users.
        """
        updated = queryset.update(lifetime_points=0)
        self.message_user(request, f"Reset lifetime_points to 0 for {updated} user(s).")
    reset_points.short_description = "Reset lifetime points to 0 for selected users"

    def award_bonus_points(self, request, queryset):
        """
        Award a small bonus of 100 points to selected users.
        (Simple example action; change amount or remove if you don't want this.)
        """
        # small safety: only run on <= 1000 users at once to avoid accidental huge updates
        count = queryset.count()
        if count > 1000:
            self.message_user(request, "Action aborted: too many users selected.", level='error')
            return
        queryset.update(lifetime_points=models.F('lifetime_points') + 100)
        self.message_user(request, f"Awarded 100 bonus points to {count} user(s).")
    award_bonus_points.short_description = "Award 100 bonus points to selected users"
