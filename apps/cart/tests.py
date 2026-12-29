from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from apps.catalog.models import Brand, Category, Product
from apps.catalog.templatetags.prices import price


class PriceFormatTests(TestCase):
    def test_filter(self):
        for value, expected in [
            (Decimal('100000.00'), '100.000'),
            (Decimal('50000'), '50.000'),
            (Decimal('1234567.50'), '1.234.568'),
            (Decimal('999.00'), '999'),
            (0, '0'),
            (None, ''),
        ]:
            with self.subTest(value=value):
                self.assertEqual(price(value), expected)

    def test_cart_response(self):
        product = Product.objects.create(
            name='Дверь', slug='door', price=Decimal('50000.00'),
            brand=Brand.objects.create(name='Б', slug='b'),
            category=Category.objects.create(name='К', slug='k'),
        )
        data = self.client.post(
            reverse('cart:add', args=[product.pk]), {'quantity': 2},
            headers={'x-requested-with': 'XMLHttpRequest'},
        ).json()
        self.assertEqual(data['cart_total'], '100.000')
        self.assertIn('2 × 50.000 ₸', data['cart_html'])
        self.assertIn('100.000 ₸', data['cart_html'])

        page = self.client.get(product.get_absolute_url()).content.decode()
        self.assertIn('₸ 50.000', page)
        self.assertIn('"price": "50000.00"', page)
