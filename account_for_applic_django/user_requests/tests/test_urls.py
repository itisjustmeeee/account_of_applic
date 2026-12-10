from django.urls import reverse, resolve


def test_user_requests_list_url():
    url = reverse('user_requests:list')

    assert resolve(url).view_name == (
        'user_requests:list'
    )


def test_user_requests_create_url():
    url = reverse('user_requests:create')

    assert resolve(url).view_name == (
        'user_requests:create'
    )


def test_user_request_detail_url(user_request_factory):
    request_item = user_request_factory()

    url = reverse(
        'user_requests:detail',
        kwargs={
            'request_id': request_item.pk
        }
    )

    assert resolve(url).view_name == (
        'user_requests:detail'
    )
