from unicodedata import category
from urllib import request

from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Avg
from django.db.models.functions import TruncDate
from openai import OpenAI
import os

from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from .models import Ticket
from .serializers import TicketSerializer


class TicketViewSet(viewsets.ModelViewSet):
    queryset = Ticket.objects.all().order_by("-created_at")
    serializer_class = TicketSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ["category", "priority", "status"]
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "priority", "status"]
    ordering = ["-created_at"]

    @action(detail=False, methods=["get"], url_path="stats")
    def stats(self, request):
        total_tickets = Ticket.objects.count()
        open_tickets = Ticket.objects.filter(status="open").count()

        # Average tickets per day
        tickets_per_day = (
            Ticket.objects
            .annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(count=Count("id"))
            .aggregate(avg=Avg("count"))
        )
        avg_tickets_per_day = tickets_per_day["avg"] or 0

        # Priority breakdown
        priority_data = (
            Ticket.objects
            .values("priority")
            .annotate(count=Count("id"))
        )
        priority_breakdown = {
            item["priority"]: item["count"] for item in priority_data
        }

        # Category breakdown
        category_data = (
            Ticket.objects
            .values("category")
            .annotate(count=Count("id"))
        )
        category_breakdown = {
            item["category"]: item["count"] for item in category_data
        }

        return Response({
            "total_tickets": total_tickets,
            "open_tickets": open_tickets,
            "avg_tickets_per_day": round(avg_tickets_per_day, 2),
            "priority_breakdown": priority_breakdown,
            "category_breakdown": category_breakdown,
        })

    @action(detail=False, methods=["post"])
    def classify(self, request):
        description = request.data.get("description")

        if not description:
            return Response(
            {"error": "Description is required"},
            status=400
        )

        description_lower = description.lower()

    # Simple rule-based classification
        if "refund" in description_lower or "charged" in description_lower:
            category = "billing"
            priority = "high"

        elif "error" in description_lower or "bug" in description_lower:
            category = "technical"
            priority = "medium"

        elif "login" in description_lower or "password" in description_lower:
            category = "account"
            priority = "medium"

        else:
           category = "other"
           priority = "low"

        return Response({
        "category": category,
        "priority": priority
    })