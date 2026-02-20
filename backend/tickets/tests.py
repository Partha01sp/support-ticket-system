from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from .models import Ticket


class TicketAPITest(APITestCase):

    def setUp(self):
        self.ticket = Ticket.objects.create(
            title="Test Ticket",
            description="Test Description",
            category="billing",
            priority="low",
            status="open"
        )

    def test_create_ticket(self):
        url = reverse('ticket-list')
        data = {
            "title": "New Ticket",
            "description": "New Desc",
            "category": "technical",
            "priority": "high",
            "status": "open"
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_filter_ticket(self):
        url = reverse('ticket-list')
        response = self.client.get(url, {"status": "open"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_search_ticket(self):
        url = reverse('ticket-list')
        response = self.client.get(url, {"search": "Test"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_stats_endpoint(self):
        url = reverse('ticket-stats')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("total_tickets", response.data)
