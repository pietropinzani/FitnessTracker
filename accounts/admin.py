from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CoachRequest, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Fitness profile', {'fields': ('role', 'coach', 'bio', 'specialties', 'height_cm', 'date_of_birth')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Fitness profile', {'fields': ('role', 'coach')}),
    )
    list_display = ('username', 'email', 'role', 'coach', 'is_staff', 'is_active')
    list_filter = UserAdmin.list_filter + ('role',)


@admin.register(CoachRequest)
class CoachRequestAdmin(admin.ModelAdmin):
    list_display = ('athlete', 'coach', 'status', 'created_at', 'responded_at')
    list_filter = ('status',)
    search_fields = ('athlete__username', 'coach__username')
