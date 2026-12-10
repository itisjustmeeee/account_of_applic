import pytest
from django.urls import reverse, resolve


@pytest.mark.parametrize(
    'url_name, kwargs',
    [
        ('category:list', {}),
        ('category:create', {}),
        ('category:edit', {'category_id': 1}),
        ('category:delete', {'category_id': 1}),
    ],
)
def test_category_urls(url_name, kwargs):
    url = reverse(url_name, kwargs=kwargs)

    match = resolve(url)

    assert match.view_name == url_name
    assert match.kwargs == kwargs
