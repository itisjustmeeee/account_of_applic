import pytest
from django.urls import reverse, resolve


@pytest.mark.parametrize(
    'url_name, kwargs',
    [
        ('answers:list', {}),
        ('answers:add', {'request_id': 1}),
        ('answers:edit', {'request_id': 1}),
        ('answers:delete', {'request_id': 1}),
    ],
)
def test_answer_urls(url_name, kwargs):
    url = reverse(url_name, kwargs=kwargs)

    match = resolve(url)

    assert match.view_name == url_name
    assert match.kwargs == kwargs
