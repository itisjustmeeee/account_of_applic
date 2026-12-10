
import pytest

from django.urls import reverse

from statuses.models import RequestStatus


@pytest.mark.django_db
def test_operator_can_change_request_status(
    client,
    operator_user,
    user_request_factory,
):
    request_item = user_request_factory()

    target_status = RequestStatus.objects.create(
        name='В работе'
    )

    client.force_login(operator_user)

    response = client.post(
        reverse(
            'user_requests:change_status',
            kwargs={
                'request_id': request_item.pk,
            }
        ),
        {
            'status': str(target_status.pk),
        }
    )

    assert response.status_code == 302

    request_item.refresh_from_db()

    assert request_item.status == target_status


@pytest.mark.django_db
def test_regular_user_cannot_change_request_status(
    client,
    request_owner,
    user_request_factory,
):
    request_item = user_request_factory(
        user=request_owner
    )

    original_status = request_item.status

    target_status = RequestStatus.objects.create(
        name='В работе'
    )

    client.force_login(request_owner)

    response = client.post(
        reverse(
            'user_requests:change_status',
            kwargs={
                'request_id': request_item.pk,
            }
        ),
        {
            'status': str(target_status.pk),
        }
    )

    assert response.status_code == 403

    request_item.refresh_from_db()

    assert request_item.status == original_status


@pytest.mark.django_db
def test_specialist_cannot_change_request_status(
    client,
    specialist_user,
    user_request_factory,
):
    request_item = user_request_factory()

    original_status = request_item.status

    target_status = RequestStatus.objects.create(
        name='В работе'
    )

    client.force_login(specialist_user)

    response = client.post(
        reverse(
            'user_requests:change_status',
            kwargs={
                'request_id': request_item.pk,
            }
        ),
        {
            'status': str(target_status.pk),
        }
    )

    assert response.status_code == 403

    request_item.refresh_from_db()

    assert request_item.status == original_status


@pytest.mark.django_db
def test_get_request_does_not_change_status(
    client,
    operator_user,
    user_request_factory,
):
    request_item = user_request_factory()

    original_status = request_item.status

    client.force_login(operator_user)

    response = client.get(
        reverse(
            'user_requests:change_status',
            kwargs={
                'request_id': request_item.pk,
            }
        ),
        {
            'status': '999999',
        }
    )

    assert response.status_code == 405

    request_item.refresh_from_db()

    assert request_item.status == original_status


@pytest.mark.django_db
def test_invalid_status_is_rejected(
    client,
    operator_user,
    user_request_factory,
):
    request_item = user_request_factory()

    original_status = request_item.status

    client.force_login(operator_user)

    response = client.post(
        reverse(
            'user_requests:change_status',
            kwargs={
                'request_id': request_item.pk,
            }
        ),
        {
            'status': '999999999',
        }
    )

    request_item.refresh_from_db()

    assert request_item.status == original_status

    assert response.status_code == 400

    if response.status_code == 200:
        assert 'form' in response.context
        assert 'status' in response.context['form'].errors
