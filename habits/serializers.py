from rest_framework import serializers

from .models import Habit


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = (
            "id",
            "user",
            "place",
            "time",
            "action",
            "is_pleasant",
            "related_habit",
            "periodicity",
            "reward",
            "duration",
            "is_public",
        )
        read_only_fields = ("user",)

    def validate(self, attrs):
        is_pleasant = attrs.get(
            "is_pleasant",
            getattr(self.instance, "is_pleasant", False),
        )
        related_habit = attrs.get(
            "related_habit",
            getattr(self.instance, "related_habit", None),
        )
        reward = attrs.get(
            "reward",
            getattr(self.instance, "reward", ""),
        )
        periodicity = attrs.get(
            "periodicity",
            getattr(self.instance, "periodicity", 1),
        )
        duration = attrs.get(
            "duration",
            getattr(self.instance, "duration", None),
        )

        if is_pleasant and (related_habit or reward):
            raise serializers.ValidationError(
                "Приятная привычка не может иметь "
                "вознаграждение или связанную привычку."
            )

        if related_habit and reward:
            raise serializers.ValidationError(
                "Нельзя одновременно указать связанную привычку " "и вознаграждение."
            )

        if related_habit and not related_habit.is_pleasant:
            raise serializers.ValidationError(
                "Связанная привычка должна быть приятной."
            )

        if related_habit and self.context["request"].user != related_habit.user:
            raise serializers.ValidationError(
                "Можно использовать только свою связанную привычку."
            )

        if periodicity > 7:
            raise serializers.ValidationError(
                "Периодичность не может быть больше 7 дней."
            )

        if duration is not None and duration > 120:
            raise serializers.ValidationError(
                "Время выполнения не может превышать 120 секунд."
            )

        return attrs
