import pytest

from django.urls import reverse

from user_requests.models import UserRequest


@pytest.mark.django_db
def test_statistics_total_values(
    client,
    test_user,
    user_request_factory,
    answer_factory,
):
    low_request = user_request_factory(
        priority=UserRequest.Priority.LOW
    )

    user_request_factory(
        priority=UserRequest.Priority.MEDIUM
    )

    user_request_factory(
        priority=UserRequest.Priority.HIGH
    )

    answer_factory(
        request_item=low_request,
        author=test_user,
    )

    client.force_login(test_user)

    response = client.get(
        reverse('statictics:list')
    )

    assert response.status_code == 200

    stats = response.context['total_stats']

    assert stats['total_requests'] == 3
    assert stats['average_priority'] == pytest.approx(2.0)
    assert stats['max_priority'] == 3
    assert stats['min_priority'] == 1
    assert stats['answered_requests'] == 1
    assert stats['unanswered_requests'] == 2


@pytest.mark.django_db
def test_statistics_categories(
    client,
    test_user,
    user_request_factory,
    category,
):
    user_request_factory(category=category)
    user_request_factory(category=category)

    client.force_login(test_user)

    response = client.get(
        reverse('statictics:list')
    )

    assert response.status_code == 200

    categories = response.context['categories_stats']

    assert len(categories) == 1
    assert categories[0]['category__name'] == category.name
    assert categories[0]['request_count'] == 2


@pytest.mark.django_db
def test_statistics_statuses(
    client,
    test_user,
    user_request_factory,
    new_status,
):
    user_request_factory(status=new_status)
    user_request_factory(status=new_status)

    client.force_login(test_user)

    response = client.get(
        reverse('statictics:list')
    )

    assert response.status_code == 200

    statuses = response.context['statuses_stats']

    assert statuses[0]['status__name'] == new_status.name
    assert statuses[0]['request_count'] == 2


@pytest.mark.django_db
def test_statistics_users(
    client,
    test_user,
    user_request_factory,
):
    user_request_factory(user=test_user)
    user_request_factory(user=test_user)

    client.force_login(test_user)

    response = client.get(
        reverse('statictics:list')
    )

    assert response.status_code == 200

    users_stats = response.context['users_stats']

    assert users_stats.count() == 1
    assert users_stats[0].requests_count == 2


@pytest.mark.django_db
def test_statistics_pagination(
    client,
    test_user,
    user_request_factory,
):
    for _ in range(12):
        user_request_factory()

    client.force_login(test_user)

    response = client.get(
        reverse('statictics:list'),
        {'page': 2},
    )

    assert response.status_code == 200

    page_obj = response.context['page_obj']

    assert page_obj.number == 2
    assert page_obj.paginator.per_page == 10
    assert len(page_obj.object_list) == 2


@pytest.mark.django_db
def test_statistics_pagination_invalid_page(
    client,
    test_user,
    user_request_factory,
):
    user_request_factory()

    client.force_login(test_user)

    response = client.get(
        reverse('statictics:list'),
        {'page': 'invalid'},
    )

    assert response.status_code == 200
    assert response.context['page_obj'].number == 1
