import time

from django.core.cache import cache
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from datetime import timedelta

from .models import Task


class DashboardView(APIView):

    permission_classes = [IsAuthenticated]

    def _build_dashboard_data(self, user):

        tasks = Task.objects.filter(user=user)

        total_tasks = tasks.count()

        completed_tasks = tasks.filter(
            status="completed"
        ).count()

        pending_tasks = tasks.filter(
            status="pending"
        ).count()

        completion_percentage = (
            (completed_tasks / total_tasks) * 100
            if total_tasks > 0
            else 0
        )

        last_24h = timezone.now() - timedelta(hours=24)

        created_last_24h = tasks.filter(
            created_at__gte=last_24h
        ).count()

        last_7_days = timezone.now() - timedelta(days=7)

        completed_last_7_days = tasks.filter(
            status="completed",
            created_at__gte=last_7_days
        ).count()

        return {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "pending_tasks": pending_tasks,
            "completion_percentage": round(
                completion_percentage,
                2
            ),
            "created_last_24h": created_last_24h,
            "completed_last_7_days": completed_last_7_days,
        }

    def get(self, request):

        start_time = time.time()

        cache_key = (
            f"dashboard:v1:{request.user.uuid}"
        )

        data = cache.get(cache_key)

        if not data:
            data = self._build_dashboard_data(
                request.user
            )

            cache.set(
                cache_key,
                data,
                timeout=60 * 10
            )

        end_time = time.time()

        print(
            f"Dashboard generated in: "
            f"{end_time - start_time:.4f} seconds"
        )

        return Response(data)