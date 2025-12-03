from uuid import UUID
from unittest import mock

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Payout, PayoutStatus


class PayoutAPITests(APITestCase):
    def setUp(self) -> None:
        self.list_url = "/api/payouts/"

    def test_create_payout_success(self):
        data = {
            "amount": "150.75",
            "currency": "USD",
            "recipient_account": "US1234567890",
            "recipient_name": "John Doe",
            "description": "Test payout",
        }

        response = self.client.post(self.list_url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Проверяем структуру ответа
        self.assertIn("id", response.data)
        self.assertEqual(response.data["amount"], data["amount"])
        self.assertEqual(response.data["currency"], data["currency"].upper())
        self.assertEqual(response.data["recipient_account"], data["recipient_account"])
        self.assertEqual(response.data["status"], PayoutStatus.PENDING)

        # Проверяем, что запись реально создана в БД
        payout_id = response.data["id"]
        self.assertTrue(Payout.objects.filter(id=payout_id).exists())
        # и что id — валидный UUID
        UUID(payout_id)


class PayoutCeleryTests(APITestCase):
    def setUp(self) -> None:
        self.list_url = "/api/payouts/"

    @mock.patch("payouts.views.process_payout")
    def test_celery_task_called_on_create(self, mock_process_payout):
        data = {
            "amount": "200.00",
            "currency": "EUR",
            "recipient_account": "DE0987654321",
            "recipient_name": "Jane Doe",
        }

        response = self.client.post(self.list_url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Проверяем, что при создании заявки была вызвана Celery-задача
        self.assertTrue(mock_process_payout.delay.called)

        # Аргументом должен быть id созданной заявки (строка UUID)
        args, kwargs = mock_process_payout.delay.call_args
        payout_id_arg = args[0]
        UUID(payout_id_arg)  # валидный UUID

        self.assertTrue(Payout.objects.filter(id=payout_id_arg).exists())
