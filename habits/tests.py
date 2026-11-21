from datetime import time

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Habit
from .serializers import HabitSerializer
from .tasks import check_habits

User = get_user_model()


class HabitSerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="12345678",
        )

    def get_data(self, **kwargs):
        data = {
            "place": "Дом",
            "time": time(8, 0),
            "action": "Выпить воду",
            "is_pleasant": False,
            "periodicity": 1,
            "reward": "",
            "duration": 60,
            "is_public": False,
        }
        data.update(kwargs)
        return data

    def test_valid_habit(self):
        serializer = HabitSerializer(
            data=self.get_data(),
            context={"request": self._request()},
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_reward_and_related_habit(self):
        pleasant_habit = Habit.objects.create(
            user=self.user,
            place="Дом",
            time=time(9, 0),
            action="Послушать музыку",
            is_pleasant=True,
            periodicity=1,
            duration=60,
        )

        serializer = HabitSerializer(
            data=self.get_data(
                reward="Шоколад",
                related_habit=pleasant_habit.id,
            ),
            context={"request": self._request()},
        )

        self.assertFalse(serializer.is_valid())

    def test_related_habit_must_be_pleasant(self):
        useful_habit = Habit.objects.create(
            user=self.user,
            place="Дом",
            time=time(9, 0),
            action="Сделать зарядку",
            is_pleasant=False,
            periodicity=1,
            duration=60,
        )

        serializer = HabitSerializer(
            data=self.get_data(
                related_habit=useful_habit.id,
            ),
            context={"request": self._request()},
        )

        self.assertFalse(serializer.is_valid())

    def test_pleasant_habit_cannot_have_reward(self):
        serializer = HabitSerializer(
            data=self.get_data(
                is_pleasant=True,
                reward="Шоколад",
            ),
            context={"request": self._request()},
        )

        self.assertFalse(serializer.is_valid())

    def test_pleasant_habit_cannot_have_related_habit(self):
        pleasant_habit = Habit.objects.create(
            user=self.user,
            place="Дом",
            time=time(9, 0),
            action="Послушать музыку",
            is_pleasant=True,
            periodicity=1,
            duration=60,
        )

        serializer = HabitSerializer(
            data=self.get_data(
                is_pleasant=True,
                related_habit=pleasant_habit.id,
            ),
            context={"request": self._request()},
        )

        self.assertFalse(serializer.is_valid())

    def test_duration_limit(self):
        serializer = HabitSerializer(
            data=self.get_data(duration=121),
            context={"request": self._request()},
        )

        self.assertFalse(serializer.is_valid())

    def test_periodicity_limit(self):
        serializer = HabitSerializer(
            data=self.get_data(periodicity=8),
            context={"request": self._request()},
        )

        self.assertFalse(serializer.is_valid())

    def _request(self):
        from rest_framework.test import APIRequestFactory

        request = APIRequestFactory().post("/api/habits/")
        request.user = self.user
        return request


class HabitAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="user1",
            email="user1@example.com",
            password="12345678",
        )

        self.other_user = User.objects.create_user(
            username="user2",
            email="user2@example.com",
            password="12345678",
        )

        self.client.force_authenticate(user=self.user)

    def create_habit(self, user=None, is_public=False):
        return Habit.objects.create(
            user=user or self.user,
            place="Дом",
            time=time(8, 0),
            action="Выпить воду",
            is_pleasant=False,
            periodicity=1,
            duration=60,
            is_public=is_public,
        )

    def test_create_habit(self):
        response = self.client.post(
            "/api/habits/",
            {
                "place": "Работа",
                "time": "09:00:00",
                "action": "Сделать зарядку",
                "is_pleasant": False,
                "periodicity": 1,
                "reward": "",
                "duration": 60,
                "is_public": False,
            },
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["user"], self.user.id)

    def test_user_sees_only_own_habits(self):
        self.create_habit()
        self.create_habit(user=self.other_user)

        response = self.client.get("/api/habits/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_public_habits_available_without_authentication(self):
        self.create_habit(
            user=self.other_user,
            is_public=True,
        )

        self.client.force_authenticate(user=None)

        response = self.client.get("/api/habits/public/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_can_view_public_habit(self):
        habit = self.create_habit(
            user=self.other_user,
            is_public=True,
        )

        response = self.client.get(
            f"/api/habits/{habit.id}/",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_cannot_view_private_habit(self):
        habit = self.create_habit(
            user=self.other_user,
            is_public=False,
        )

        response = self.client.get(
            f"/api/habits/{habit.id}/",
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_cannot_update_other_user_habit(self):
        habit = self.create_habit(
            user=self.other_user,
        )

        response = self.client.patch(
            f"/api/habits/{habit.id}/",
            {
                "action": "Изменить привычку",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_cannot_delete_other_user_habit(self):
        habit = self.create_habit(
            user=self.other_user,
        )

        response = self.client.delete(
            f"/api/habits/{habit.id}/",
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class CeleryTaskTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="celeryuser",
            email="celery@example.com",
            password="12345678",
        )

    def test_check_habits(self):
        Habit.objects.create(
            user=self.user,
            place="Дом",
            time=time(8, 0),
            action="Выпить воду",
            is_pleasant=False,
            periodicity=1,
            duration=60,
        )

        result = check_habits()

        self.assertIn("Проверено привычек:", result)
