import pytest

from django.urls import reverse

from user_requests.models import UserRequest
from statuses.models import RequestStatus
from answers.models import Answer


@pytest.mark.django_db
def test_complete_request_workflow(
    client,
    request_owner,
    operator_user,
    specialist_user,
    category,
):
    new_status, _ = RequestStatus.objects.get_or_create(
        name='Новая'
    )

    in_progress_status, _ = RequestStatus.objects.get_or_create(
        name='В работе'
    )

    completed_status, _ = RequestStatus.objects.get_or_create(
        name='Завершена'
    )

    client.force_login(request_owner)

    response = client.post(
        reverse('user_requests:create'),
        {
            'category': category.pk,
            'description': 'Проверка полного жизненного цикла заявки',
            'priority': UserRequest.Priority.MEDIUM,
        },
    )

    assert response.status_code == 302

    request_item = UserRequest.objects.get(
        user=request_owner,
        description='Проверка полного жизненного цикла заявки',
    )

    assert request_item.status_id == new_status.pk

    client.force_login(operator_user)

    response = client.post(
        reverse(
            'user_requests:change_status',
            kwargs={'request_id': request_item.pk},
        ),
        {
            'status': in_progress_status.pk,
        },
    )

    assert response.status_code == 302

    request_item.refresh_from_db()

    assert request_item.status_id == in_progress_status.pk

    client.force_login(specialist_user)

    response = client.post(
        reverse(
            'answers:add',
            kwargs={'request_id': request_item.pk},
        ),
        {
            'text': 'Заявка обработана. Ответ специалиста.',
        },
    )

    assert response.status_code == 302

    answer = Answer.objects.get(request=request_item)

    assert answer.author_id == specialist_user.pk
    assert answer.text == 'Заявка обработана. Ответ специалиста.'

    request_item.refresh_from_db()

    assert request_item.status_id == completed_status.pk
