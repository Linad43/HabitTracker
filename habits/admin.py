from django.contrib import admin

from .models import Habit


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "action",
        "is_pleasant",
        "periodicity",
        "is_public",
    )
    list_filter = (
        "is_pleasant",
        "is_public",
    )
