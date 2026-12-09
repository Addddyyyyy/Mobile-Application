from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "first_name", "last_name", "role", "student_id", "is_active")
    list_filter = ("role", "is_active")
    search_fields = ("username", "first_name", "last_name", "student_id")
    fieldsets = UserAdmin.fieldsets + (("Records system", {"fields": ("role", "student_id", "course", "phone")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Records system", {"fields": ("role", "student_id", "course", "phone")}),)
