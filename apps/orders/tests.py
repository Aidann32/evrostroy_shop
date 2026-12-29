from unittest.mock import patch

from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import Order


class OrderNumberTests(TestCase):
    def test_number_is_six_digits(self):
        order = Order.objects.create(phone='77001234567')
        self.assertRegex(order.order_number, r'^[1-9][0-9]{5}$')

    def test_number_does_not_change_on_update(self):
        order = Order.objects.create()
        number = order.order_number
        order.comment = 'изменён'
        order.save()
        order.refresh_from_db()
        self.assertEqual(order.order_number, number)

    @patch('apps.orders.models.generate_order_number', side_effect=['111111', '111111', '222222'])
    def test_taken_number_is_skipped(self, _):
        Order.objects.create()
        self.assertEqual(Order.objects.create().order_number, '222222')

    def test_retries_when_number_taken_between_check_and_insert(self):
        Order.objects.create(order_number='111111')
        real_filter = Order.objects.filter
        calls = []

        def stale_first_check(**kwargs):
            calls.append(kwargs)
            # Первая проверка "не видит" заказ, созданный параллельным запросом
            return Order.objects.none() if len(calls) == 1 else real_filter(**kwargs)

        with (
            patch('apps.orders.models.generate_order_number', side_effect=['111111', '222222']),
            patch.object(Order.objects, 'filter', side_effect=stale_first_check),
        ):
            order = Order.objects.create()
        self.assertEqual(order.order_number, '222222')
        self.assertEqual(Order.objects.count(), 2)

    def test_database_rejects_duplicate(self):
        Order.objects.create(order_number='111111')
        with self.assertRaises(IntegrityError), transaction.atomic():
            Order.objects.create(order_number='111111')
