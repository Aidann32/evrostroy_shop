import secrets

from django.db import IntegrityError, models, transaction

ORDER_NUMBER_MAX_ATTEMPTS = 20


def generate_order_number() -> str:
    """Случайный номер из 6 цифр, без ведущего нуля (100000–999999)."""
    return str(100_000 + secrets.randbelow(900_000))


class Order(models.Model):
    # unique=True создаёт уникальный индекс в БД
    order_number = models.CharField('Номер заказа', max_length=6, editable=False, unique=True)
    phone = models.CharField('Телефон', max_length=20, blank=True)
    comment = models.TextField('Комментарий', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    # статус можно добавить позже (new, processing и т.д.)

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']

    def __str__(self):
        return self.order_number

    def save(self, *args, **kwargs):
        if self.order_number:
            return super().save(*args, **kwargs)

        for _ in range(ORDER_NUMBER_MAX_ATTEMPTS):
            number = generate_order_number()
            if Order.objects.filter(order_number=number).exists():
                continue

            self.order_number = number
            try:
                # savepoint, чтобы ошибка вставки не сломала внешнюю транзакцию
                with transaction.atomic():
                    return super().save(*args, **kwargs)
            except IntegrityError:
                self.order_number = ''
                # Номер мог занять параллельный запрос между проверкой и вставкой.
                # Если дело не в номере — это другая ошибка, пробрасываем её.
                if not Order.objects.filter(order_number=number).exists():
                    raise

        raise RuntimeError('Не удалось подобрать уникальный номер заказа')

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('catalog.Product', on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)  # цена на момент заказа

    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'

    def __str__(self):
        return f'{self.product.name} × {self.quantity}'