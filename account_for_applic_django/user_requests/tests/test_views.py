import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_requests_list_page(
    client,
    request_owner,
    user_request_factory,
):
    user_request_factory(user=request_owner)

    client.force_login(request_owner)

    response = client.get(
        reverse('user_requests:list')
    )

    assert response.status_code == 200
    assert 'requests' in response.context
    assert response.context['requests_count'] == 1


@pytest.mark.django_db
def test_request_detail_page(
    client,
    request_owner,
    user_request_factory,
):
    request_item = user_request_factory(
        user=request_owner
    )

    client.force_login(request_owner)

    response = client.get(
        reverse(
            'user_requests:detail',
            kwargs={
                'request_id': request_item.pk
            }
        )
    )

    assert response.status_code == 200
    assert response.context['request_item'] == request_item
