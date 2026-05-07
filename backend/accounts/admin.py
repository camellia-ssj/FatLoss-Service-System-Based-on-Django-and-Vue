from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'check_in_count', 'current_streak', 'date_joined']
    fieldsets = UserAdmin.fieldsets + (
        ('扩展信息', {'fields': ('bio', 'avatar', 'check_in_count', 'current_streak', 'last_check_in')}),
    )
