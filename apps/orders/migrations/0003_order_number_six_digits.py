import secrets
import uuid

from django.db import migrations, models


def uuid_to_six_digits(apps, schema_editor):
    """Выдаёт существующим заказам новые уникальные 6-значные номера."""
    Order = apps.get_model('orders', 'Order')
    used = set()
    for pk in Order.objects.order_by('pk').values_list('pk', flat=True):
        number = str(100_000 + secrets.randbelow(900_000))
        while number in used:
            number = str(100_000 + secrets.randbelow(900_000))
        used.add(number)
        Order.objects.filter(pk=pk).update(order_number=number)


def six_digits_to_uuid(apps, schema_editor):
    Order = apps.get_model('orders', 'Order')
    for pk in Order.objects.values_list('pk', flat=True):
        Order.objects.filter(pk=pk).update(order_number=str(uuid.uuid4()))


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0002_alter_order_options_alter_orderitem_options'),
    ]

    operations = [
        # Сначала расширяем до varchar(36), чтобы поместились старые UUID,
        # затем перенумеровываем заказы и сужаем поле до 6 символов.
        migrations.AlterField(
            model_name='order',
            name='order_number',
            field=models.CharField(editable=False, max_length=36, unique=True, verbose_name='Номер заказа'),
        ),
        migrations.RunPython(uuid_to_six_digits, six_digits_to_uuid),
        migrations.AlterField(
            model_name='order',
            name='order_number',
            field=models.CharField(editable=False, max_length=6, unique=True, verbose_name='Номер заказа'),
        ),
    ]
