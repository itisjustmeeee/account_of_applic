
import pytest

from django.urls import reverse
from .test_models import UserRequest
from statuses.models import RequestStatus
from user_requests.forms import UserRequestUpdateForm


@pytest.mark.django_db
def test_user_cannot_change_request_owner_through_post(
    client,
    request_owner,
    test_user,
    user_request_factory,
):
    request_item = user_request_factory(
        user=request_owner,
    )

    client.force_login(request_owner)

    response = client.post(
        reverse(
            'user_requests:edit',
            kwargs={'request_id': request_item.pk},
        ),
        {
            'category': request_item.category.pk,
            'description': 'Изменённое описание',
            'priority': request_item.priority,
            'user': test_user.pk,
        },
    )

    assert response.status_code == 302

    request_item.refresh_from_db()

    assert request_item.user_id == request_owner.pk
    assert request_item.user_id != test_user.pk
    assert request_item.description == 'Изменённое описание'


@pytest.mark.django_db
def test_user_cannot_edit_foreign_request(
    client,
    request_owner,
    test_user,
    user_request_factory,
):
    request_item = user_request_factory(
        user=test_user,
    )

    original_description = request_item.description

    client.force_login(request_owner)

    response = client.post(
        reverse(
            'user_requests:edit',
            kwargs={'request_id': request_item.pk},
        ),
        {
            'category': request_item.category.pk,
            'description': 'Попытка изменить чужую заявку',
            'priority': request_item.priority,
        },
    )

    assert response.status_code == 404

    request_item.refresh_from_db()

    assert request_item.description == original_description
    assert request_item.user_id == test_user.pk


@pytest.mark.django_db
def test_user_cannot_delete_foreign_request(
    client,
    request_owner,
    test_user,
    user_request_factory,
):
    request_item = user_request_factory(
        user=test_user,
    )

    request_id = request_item.pk

    client.force_login(request_owner)

    response = client.post(
        reverse(
            'user_requests:delete',
            kwargs={'request_id': request_id},
        )
    )

    assert response.status_code == 404

    assert UserRequest.objects.filter(
        pk=request_id,
    ).exists()


@pytest.mark.django_db
def test_user_cannot_change_fields_outside_update_form(
    client,
    request_owner,
    test_user,
    user_request_factory,
    new_status,
):
    request_item = user_request_factory(
        user=request_owner,
    )

    original_status = request_item.status
    original_owner = request_item.user

    client.force_login(request_owner)

    response = client.post(
        reverse(
            'user_requests:edit',
            kwargs={'request_id': request_item.pk},
        ),
        {
            'category': request_item.category.pk,
            'description': 'Новое описание заявки',
            'priority': request_item.priority,

            'user': test_user.pk,
            'status': new_status.pk,
        },
    )

    assert response.status_code == 302

    request_item.refresh_from_db()

    assert request_item.description == 'Новое описание заявки'

    assert request_item.user_id == original_owner.pk
    assert request_item.status == original_status


@pytest.mark.django_db
def test_user_cannot_change_owner_or_status(
    client,
    request_owner,
    test_user,
    user_request_factory,
):
    request_item = user_request_factory(
        user=request_owner,
    )

    original_status_id = request_item.status_id

    another_status, _ = RequestStatus.objects.get_or_create(
        name='Запрещённый тестовый статус'
    )

    client.force_login(request_owner)

    response = client.post(
        reverse(
            'user_requests:edit',
            kwargs={'request_id': request_item.pk},
        ),
        {
            'category': request_item.category_id,
            'description': 'Обновлённое описание',
            'priority': request_item.priority,

            'user': test_user.pk,
            'status': another_status.pk,
        },
    )

    assert response.status_code == 302

    request_item.refresh_from_db()

    assert request_item.user_id == request_owner.pk

    assert request_item.status_id == original_status_id

    assert request_item.description == 'Обновлённое описание'


@pytest.mark.django_db
def test_update_form_contains_only_allowed_fields():
    form = UserRequestUpdateForm()

    assert set(form.fields) == {
        'category',
        'description',
        'priority',
        'attachment',
    }

    assert 'user' not in form.fields
    assert 'status' not in form.fields
