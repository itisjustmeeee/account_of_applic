import pytest

from user_requests.models import UserRequest
from django.db.models.deletion import ProtectedError


@pytest.mark.django_db
def test_create_user_request(
    user_request_factory,
    test_user,
    category,
    new_status,
):
    request_item = user_request_factory()

    assert request_item.pk is not None
    assert request_item.user == test_user
    assert request_item.category == category
    assert request_item.status == new_status
    assert request_item.description == (
        'Тестовое описание заявки'
    )
    assert request_item.priority == UserRequest.Priority.MEDIUM


@pytest.mark.django_db
def test_user_request_relationships(
    user_request_factory,
    test_user,
    category,
    new_status,
):
    request_item = user_request_factory()

    assert test_user.requests.filter(
        pk=request_item.pk
    ).exists()

    assert category.requests.filter(
        pk=request_item.pk
    ).exists()

    assert new_status.requests.filter(
        pk=request_item.pk
    ).exists()


@pytest.mark.django_db
def test_category_cannot_be_deleted_if_has_requests(
    category,
    user_request_factory,
):
    user_request_factory()

    with pytest.raises(ProtectedError):
        category.delete()


@pytest.mark.django_db
def test_status_cannot_be_deleted_if_has_requests(
    new_status,
    user_request_factory,
):
    user_request_factory()

    with pytest.raises(ProtectedError):
        new_status.delete()


@pytest.mark.django_db
@pytest.mark.parametrize(
    'priority, expected',
    [
        ('low', 1),
        ('medium', 2),
        ('high', 3),
    ],
)
def test_generated_priority_number(
    user_request_factory,
    priority,
    expected,
):
    request_item = user_request_factory(
        priority=priority
    )

    request_item.refresh_from_db()

    assert request_item.priority_number == expected
