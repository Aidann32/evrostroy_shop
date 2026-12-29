from django import template

register = template.Library()


@register.filter
def elided_pages(paginator, number):
    """Номера страниц с многоточием: 1 … 5 [6] 7 … 20."""
    return paginator.get_elided_page_range(number, on_each_side=1, on_ends=1)
