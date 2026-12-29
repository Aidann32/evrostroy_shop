from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from django import template

register = template.Library()


@register.filter
def price(value):
    """Цена без десятичной части, с точкой между тысячами: 100000.00 → 100.000."""
    try:
        amount = Decimal(str(value)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
    except InvalidOperation:
        return ''
    return f'{amount:,}'.replace(',', '.')
