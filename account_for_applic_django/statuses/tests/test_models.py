import pytest

from django.db import IntegrityError, transaction

from statuses.models import RequestStatus
from django.db.models.deletion import ProtectedError


@pytest.mark.django_db
def test_create_request_status():
    status = RequestStatus.objects.create(
        name='В работе'
    )

    assert status.pk is not None
    assert status.name == 'В работе'


@pytest.mark.django_db
def test_request_status_str():
    status = RequestStatus.objects.create(
        name='На проверке'
    )

    assert str(status) == 'На проверке'


@pytest.mark.django_db
def test_request_status_name_is_unique(new_status):
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            RequestStatus.objects.create(
                name=new_status.name
            )


@pytest.mark.django_db
def test_request_status_ordering():
    first = RequestStatus.objects.create(
        name='Первый статус'
    )

    second = RequestStatus.objects.create(
        name='Второй статус'
    )

    statuses = list(RequestStatus.objects.all())

    assert statuses == [first, second]


@pytest.mark.django_db
def test_status_cannot_be_deleted_if_has_requests(
    new_status,
    user_request_factory,
):
    user_request_factory(status=new_status)

    with pytest.raises(ProtectedError):
        new_status.delete()
