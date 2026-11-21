from datetime import datetime

from celery import shared_task
from django.utils import timezone

from .models import Habit


@shared_task
def check_habits():
    now = timezone.localtime()
    current_time = now.time()

    habits = Habit.objects.filter(time__hour=current_time.hour)

    for habit in habits:
        print(f"Напоминание: {habit.user.email} — " f"{habit.action} в {habit.place}")

    return f"Проверено привычек: {habits.count()}"
