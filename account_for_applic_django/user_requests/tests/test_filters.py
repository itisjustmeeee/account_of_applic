
import pytest

from django.urls import reverse

from category.models import Category
from statuses.models import RequestStatus

from user_requests.models import UserRequest


def get_request_ids(response):
    """
    Получает ID заявок, отображённых
    в результате фильтрации.
    """
    requests = response.context['requests']

    return {
        request_item.pk
        for request_item in requests
    }


@pytest.mark.django_db
def test_search_by_request_number(
    client,
    operator_user,
    user_request_factory,
):
    target_request = user_request_factory(
        description='Заявка для поиска по номеру'
    )

    other_request = user_request_factory(
        description='Другая заявка'
    )

    client.force_login(operator_user)

    response = client.get(
        reverse('user_requests:list'),
        {
            'search': str(target_request.pk),
        }
    )

    assert response.status_code == 200

    request_ids = get_request_ids(response)

    assert target_request.pk in request_ids
    assert other_request.pk not in request_ids


@pytest.mark.django_db
def test_search_by_description(
    client,
    operator_user,
    user_request_factory,
):
    target_request = user_request_factory(
        description='Не работает отопление в комнате'
    )

    other_request = user_request_factory(
        description='Протекает водопроводный кран'
    )

    client.force_login(operator_user)

    response = client.get(
        reverse('user_requests:list'),
        {
            'search': 'отопление',
        }
    )

    assert response.status_code == 200

    request_ids = get_request_ids(response)

    assert target_request.pk in request_ids
    assert other_request.pk not in request_ids


@pytest.mark.django_db
def test_filter_by_category(
    client,
    operator_user,
    user_request_factory,
    category,
):
    other_category = Category.objects.create(
        name='Другая категория'
    )

    target_request = user_request_factory(
        category=category
    )

    other_request = user_request_factory(
        category=other_category
    )

    client.force_login(operator_user)

    response = client.get(
        reverse('user_requests:list'),
        {
            'category': str(category.pk),
        }
    )

    assert response.status_code == 200

    request_ids = get_request_ids(response)

    assert target_request.pk in request_ids
    assert other_request.pk not in request_ids


@pytest.mark.django_db
def test_filter_by_status(
    client,
    operator_user,
    user_request_factory,
    new_status,
):
    other_status = RequestStatus.objects.create(
        name='В работе'
    )

    target_request = user_request_factory(
        status=new_status
    )

    other_request = user_request_factory(
        status=other_status
    )

    client.force_login(operator_user)

    response = client.get(
        reverse('user_requests:list'),
        {
            'status': str(new_status.pk),
        }
    )

    assert response.status_code == 200

    request_ids = get_request_ids(response)

    assert target_request.pk in request_ids
    assert other_request.pk not in request_ids


@pytest.mark.django_db
def test_filter_by_priority(
    client,
    operator_user,
    user_request_factory,
):
    target_request = user_request_factory(
        priority=UserRequest.Priority.HIGH
    )

    other_request = user_request_factory(
        priority=UserRequest.Priority.LOW
    )

    client.force_login(operator_user)

    response = client.get(
        reverse('user_requests:list'),
        {
            'priority': UserRequest.Priority.HIGH,
        }
    )

    assert response.status_code == 200

    request_ids = get_request_ids(response)

    assert target_request.pk in request_ids
    assert other_request.pk not in request_ids


@pytest.mark.django_db
def test_multiple_filters(
    client,
    operator_user,
    user_request_factory,
    category,
    new_status,
    answer_factory,
):
    other_category = Category.objects.create(
        name='Другая категория'
    )

    other_status = RequestStatus.objects.create(
        name='В работе'
    )

    target_request = user_request_factory(
        category=category,
        status=new_status,
        priority=UserRequest.Priority.HIGH,
        description='Протекает кран на кухне',
    )

    user_request_factory(
        category=other_category,
        status=new_status,
        priority=UserRequest.Priority.HIGH,
        description='Протекает кран на кухне',
    )

    user_request_factory(
        category=category,
        status=other_status,
        priority=UserRequest.Priority.HIGH,
        description='Протекает кран на кухне',
    )

    user_request_factory(
        category=category,
        status=new_status,
        priority=UserRequest.Priority.LOW,
        description='Протекает кран на кухне',
    )

    answered_request = user_request_factory(
        category=category,
        status=new_status,
        priority=UserRequest.Priority.HIGH,
        description='Протекает кран на кухне',
    )

    answer_factory(
        request_item=answered_request,
        author=operator_user,
    )

    client.force_login(operator_user)

    response = client.get(
        reverse('user_requests:list'),
        {
            'search': 'протекает',
            'category': str(category.pk),
            'status': str(new_status.pk),
            'priority': UserRequest.Priority.HIGH,
            'unanswered_only': 'on',
        }
    )

    assert response.status_code == 200

    request_ids = get_request_ids(response)

    assert request_ids == {target_request.pk}


@pytest.mark.django_db
def test_filter_unanswered_requests(
    client,
    operator_user,
    user_request_factory,
    answer_factory,
):
    unanswered_request = user_request_factory(
        description='Заявка без ответа'
    )

    answered_request = user_request_factory(
        description='Заявка с ответом'
    )

    answer_factory(
        request_item=answered_request,
        author=operator_user,
    )

    client.force_login(operator_user)

    response = client.get(
        reverse('user_requests:list'),
        {
            'unanswered_only': 'on',
        }
    )

    assert response.status_code == 200

    request_ids = get_request_ids(response)

    assert unanswered_request.pk in request_ids
    assert answered_request.pk not in request_ids
