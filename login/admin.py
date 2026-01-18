from django.contrib import admin
from django.utils import timezone
from datetime import timedelta
from django.contrib.admin import SimpleListFilter
from django.db import models

from .models import User, UserSession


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
            return queryset.filter(signup_date__gte=now - timedelta(days=7))
        if value == 'month':
            return queryset.filter(signup_date__year=now.year, signup_date__month=now.month)
        if value == 'year':
            return queryset.filter(signup_date__year=now.year)

        return queryset


class PointsRangeFilter(SimpleListFilter):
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
        'name',
        'email',
        'age',
        'gender',
        'phone',
        'signup_date',
        'total_time_spent',
        'lifetime_points',
    )

    search_fields = ('name', 'email', 'phone')
    list_filter = (GenderSimpleFilter, SignupDateFilter, PointsRangeFilter)
    ordering = ('-signup_date',)

    actions = ['reset_points', 'award_bonus_points']

    def reset_points(self, request, queryset):
        updated = queryset.update(lifetime_points=0)
        self.message_user(request, f"Reset lifetime points for {updated} user(s).")

    reset_points.short_description = "Reset lifetime points"

    def award_bonus_points(self, request, queryset):
        count = queryset.count()
        if count > 1000:
            self.message_user(request, "Too many users selected.", level='error')
            return

        queryset.update(lifetime_points=models.F('lifetime_points') + 100)
        self.message_user(request, f"Awarded 100 points to {count} user(s).")

    award_bonus_points.short_description = "Award 100 bonus points"


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = (
        'email',
        'location',
        'session_start',
        'session_end',
        'session_duration',
        'is_active',
        'ended_cleanly',
    )

    list_filter = ('location', 'is_active', 'ended_cleanly')
    search_fields = ('email', 'location')
    ordering = ('-session_start',)

    readonly_fields = (
        'user',
        'name',
        'email',
        'age',
        'gender',
        'location',
        'session_start',
        'session_end',
        'session_duration',
        'last_heartbeat',
        'is_active',
        'ended_cleanly',
    )
