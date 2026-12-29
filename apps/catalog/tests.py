from django.test import TestCase
from django.urls import reverse

from .models import Brand, Category, Product


class ProductPaginationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        brand = Brand.objects.create(name='Бренд')
        cls.category = Category.objects.create(name='Двери')
        for i in range(25):
            Product.objects.create(
                name=f'Дверь {i}', slug=f'door-{i}', price=1000, brand=brand, category=cls.category,
            )

    def test_pages_cover_all_products_once(self):
        for url in (reverse('product_list'), self.category.get_absolute_url()):
            with self.subTest(url=url):
                pages = [list(self.client.get(url, {'page': n}).context['products']) for n in (1, 2, 3)]
                self.assertEqual([len(p) for p in pages], [10, 10, 5])
                self.assertEqual(len({p.pk for page in pages for p in page}), 25)

    def test_invalid_page_does_not_fail(self):
        url = reverse('product_list')
        self.assertEqual(self.client.get(url, {'page': 'abc'}).context['products'].number, 1)
        self.assertEqual(self.client.get(url, {'page': 999}).context['products'].number, 3)

    def test_search_keeps_query_and_shows_total(self):
        response = self.client.get(reverse('product_list'), {'q': 'Дверь'})
        self.assertContains(response, 'Найдено товаров: 25')
        self.assertContains(response, 'q=%D0%94%D0%B2%D0%B5%D1%80%D1%8C&amp;page=2')

    def test_canonical_points_to_current_page(self):
        url = self.category.get_absolute_url()
        self.assertContains(self.client.get(url, {'page': 2}), f'{url}?page=2">')
        self.assertContains(self.client.get(url), f'{url}">')

    def test_no_pagination_for_single_page(self):
        response = self.client.get(reverse('product_list'), {'q': 'Дверь 24'})
        self.assertNotContains(response, 'product-pagination')
