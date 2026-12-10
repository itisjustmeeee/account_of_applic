import pytest

from users.permissions import get_accessible_requests


@pytest.mark.django_db
def test_user_sees_only_own_requests(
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

    result = get_accessible_requests(request_owner)

    result_ids = set(
        result.values_list('id', flat=True)
    )

    assert own_request.id in result_ids
    assert foreign_request.id not in result_ids


@pytest.mark.django_db
def test_operator_sees_all_requests(
    operator_user,
    request_owner,
    test_user,
    user_request_factory,
):
    first_request = user_request_factory(
        user=request_owner
    )

    second_request = user_request_factory(
        user=test_user
    )

    result = get_accessible_requests(operator_user)

    result_ids = set(
        result.values_list('id', flat=True)
    )

    assert first_request.id in result_ids
    assert second_request.id in result_ids
