import pytest
from django.urls import reverse, resolve


@pytest.mark.parametrize(
    'url_name, kwargs',
    [
        ('users:list', {}),
        ('users:detail', {'user_id': 1}),
        ('users:profile', {}),
        ('users:profile_edit', {}),
    ],
)
def test_user_urls(url_name, kwargs):
    url = reverse(url_name, kwargs=kwargs)

    match = resolve(url)

    assert match.view_name == url_name
    assert match.kwargs == kwargs
