import pytest

from django.urls import reverse

from statuses.models import RequestStatus


@pytest.mark.django_db
def test_operator_permissions(operator_user):
    assert operator_user.has_perm(
        'user_requests.view_userrequest'
    )

    assert operator_user.has_perm(
        'user_requests.view_all_requests'
    )

    assert operator_user.has_perm(
        'user_requests.change_request_status'
    )

    assert not operator_user.has_perm(
        'answers.add_answer'
    )


@pytest.mark.django_db
def test_specialist_permissions(specialist_user):
    assert specialist_user.has_perm(
        'user_requests.view_userrequest'
    )

    assert specialist_user.has_perm(
        'user_requests.view_all_requests'
    )

    assert specialist_user.has_perm(
        'answers.view_answer'
    )

    assert specialist_user.has_perm(
        'answers.add_answer'
    )

    assert specialist_user.has_perm(
        'answers.change_answer'
    )

    assert not specialist_user.has_perm(
        'user_requests.change_request_status'
    )

    assert not specialist_user.has_perm(
        'answers.delete_answer'
    )


@pytest.mark.django_db
def test_regular_user_permissions(request_owner):
    assert request_owner.has_perm(
        'user_requests.add_userrequest'
    )

    assert request_owner.has_perm(
        'user_requests.change_own_request'
    )

    assert request_owner.has_perm(
        'user_requests.delete_own_request'
    )

    assert not request_owner.has_perm(
        'user_requests.view_all_requests'
    )

    assert not request_owner.has_perm(
        'user_requests.change_request_status'
    )

    assert not request_owner.has_perm(
        'answers.add_answer'
    )


@pytest.mark.django_db
def test_operator_can_change_status_but_cannot_add_answer(
    client,
    operator_user,
    user_request_factory,
):
    request_item = user_request_factory()

    working_status, _ = RequestStatus.objects.get_or_create(
        name='В работе'
    )

    client.force_login(operator_user)

    response = client.post(
        reverse(
            'user_requests:change_status',
            kwargs={'request_id': request_item.pk},
        ),
        {
            'status': working_status.pk,
        },
    )

    assert response.status_code == 302

    request_item.refresh_from_db()

    assert request_item.status_id == working_status.pk

    response = client.get(
        reverse(
            'answers:add',
            kwargs={'request_id': request_item.pk},
        )
    )

    assert response.status_code == 403


@pytest.mark.django_db
def test_specialist_can_add_answer_but_cannot_change_status(
    client,
    specialist_user,
    user_request_factory,
):
    request_item = user_request_factory()
    original_status_id = request_item.status_id

    client.force_login(specialist_user)

    response = client.get(
        reverse(
            'answers:add',
            kwargs={'request_id': request_item.pk},
        )
    )

    assert response.status_code == 200

    another_status, _ = RequestStatus.objects.get_or_create(
        name='В работе'
    )

    response = client.post(
        reverse(
            'user_requests:change_status',
            kwargs={'request_id': request_item.pk},
        ),
        {
            'status': another_status.pk,
        },
    )

    assert response.status_code == 403

    request_item.refresh_from_db()

    assert request_item.status_id == original_status_id
