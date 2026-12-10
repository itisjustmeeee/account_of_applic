import pytest
from django.urls import reverse
from user_requests.models import UserRequest


@pytest.mark.django_db
def test_user_sees_only_own_requests(
    client,
    request_owner,
    test_user,
    user_request_factory,
):
    own_request = user_request_factory(
        user=request_owner
    )

    foreign_request = user_request_factory(
        user=test_user
    )

    client.force_login(request_owner)

    response = client.get(
        reverse('user_requests:list')
    )

    assert response.status_code == 200

    request_ids = {
        item.pk
        for item in response.context['requests']
    }

    assert own_request.pk in request_ids
    assert foreign_request.pk not in request_ids


@pytest.mark.django_db
def test_user_cannot_view_foreign_request(
    client,
    request_owner,
    test_user,
    user_request_factory,
):
    foreign_request = user_request_factory(
        user=test_user
    )

    client.force_login(request_owner)

    response = client.get(
        reverse(
            'user_requests:detail',
            kwargs={
                'request_id': foreign_request.pk
            }
        )
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_user_cannot_edit_foreign_request(
    client,
    request_owner,
    test_user,
    user_request_factory,
):
    foreign_request = user_request_factory(
        user=test_user
    )

    client.force_login(request_owner)

    response = client.get(
        reverse(
            'user_requests:edit',
            kwargs={
                'request_id': foreign_request.pk
            }
        )
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_user_cannot_delete_foreign_request(
    client,
    request_owner,
    test_user,
    user_request_factory,
):
    foreign_request = user_request_factory(
        user=test_user
    )

    client.force_login(request_owner)

    response = client.post(
        reverse(
            'user_requests:delete',
            kwargs={
                'request_id': foreign_request.pk,
            }
        )
    )

    assert response.status_code == 404

    assert UserRequest.objects.filter(
        pk=foreign_request.pk
    ).exists()


@pytest.mark.django_db
def test_operator_can_view_all_requests(
    client,
    operator_user,
    request_owner,
    test_user,
    user_request_factory,
):
    first = user_request_factory(user=request_owner)
    second = user_request_factory(user=test_user)

    client.force_login(operator_user)

    response = client.get(
        reverse('user_requests:list')
    )

    assert response.status_code == 200

    request_ids = {
        item.pk
        for item in response.context['requests']
    }

    assert first.pk in request_ids
    assert second.pk in request_ids
