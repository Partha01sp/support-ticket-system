from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Ticket


class TicketAPITestCase(APITestCase):

    def setUp(self):
        self.ticket = Ticket.objects.create(
            title="Test Ticket",
            description="Test description",
            category="billing",
            priority="low",
            status="open"
        )

    def test_create_ticket(self):
        url = reverse("ticket-list")
        data = {
            "title": "New Ticket",
            "description": "New description",
            "category": "technical",
            "priority": "medium",
            "status": "open"
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_filter_ticket_by_category(self):
        url = reverse("ticket-list") + "?category=billing"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_stats_endpoint(self):
        url = reverse("ticket-stats")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("total_tickets", response.data)

    def test_classify_endpoint(self):
        url = reverse("ticket-classify")
        data = {"description": "I was charged twice"}
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("category", response.data)
        self.assertIn("priority", response.data)