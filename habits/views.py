from typing import TYPE_CHECKING, cast

from django.db.models import Q
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import Habit
from .serializers import HabitSerializer

if TYPE_CHECKING:
    from users.models import User


class HabitViewSet(viewsets.ModelViewSet):
    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated]
    queryset = Habit.objects.all()

    def get_queryset(self):
        user = self.request.user

        if not user.is_authenticated:
            return Habit.objects.none()

        user = cast("User", user)

        if self.action == "list":
            return Habit.objects.filter(user=user)

        if self.action == "retrieve":
            return Habit.objects.filter(Q(user=user) | Q(is_public=True))

        return Habit.objects.filter(user=user)

    def get_permissions(self):
        if self.action == "public_habits":
            return [AllowAny()]

        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(
        detail=False,
        methods=["get"],
        url_path="public",
    )
    def public_habits(self, request):
        habits = Habit.objects.filter(is_public=True)
        page = self.paginate_queryset(habits)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(habits, many=True)
        return Response(serializer.data)
