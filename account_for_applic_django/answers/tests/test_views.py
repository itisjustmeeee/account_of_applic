import pytest

from django.urls import reverse

from answers.models import Answer


@pytest.mark.django_db
def test_specialist_can_open_answers_list(
    client,
    specialist_user,
):
    client.force_login(specialist_user)

    response = client.get(
        reverse('answers:list')
    )

    assert response.status_code == 200


@pytest.mark.django_db
def test_operator_cannot_open_answers_list(
    client,
    operator_user,
):
    client.force_login(operator_user)

    response = client.get(
        reverse('answers:list')
    )

    assert response.status_code == 403


@pytest.mark.django_db
def test_specialist_can_create_answer(
    client,
    specialist_user,
    user_request_factory,
    completed_status,
):
    request_item = user_request_factory()

    client.force_login(specialist_user)

    response = client.post(
        reverse(
            'answers:add',
            kwargs={
                'request_id': request_item.pk,
            }
        ),
        {
            'text': 'Проблема устранена',
        }
    )

    assert response.status_code == 302

    answer = Answer.objects.get(
        request=request_item
    )

    assert answer.text == 'Проблема устранена'
    assert answer.author == specialist_user

    request_item.refresh_from_db()

    assert request_item.status == completed_status


@pytest.mark.django_db
def test_operator_cannot_create_answer(
    client,
    operator_user,
    user_request_factory,
):
    request_item = user_request_factory()

    client.force_login(operator_user)

    response = client.post(
        reverse(
            'answers:add',
            kwargs={
                'request_id': request_item.pk,
            }
        ),
        {
            'text': 'Попытка создать ответ',
        }
    )

    assert response.status_code == 403

    assert not Answer.objects.filter(
        request=request_item
    ).exists()


@pytest.mark.django_db
def test_cannot_create_second_answer(
    client,
    specialist_user,
    user_request_factory,
    answer_factory,
):
    request_item = user_request_factory()

    answer_factory(
        request_item=request_item,
        author=specialist_user,
    )

    client.force_login(specialist_user)

    response = client.get(
        reverse(
            'answers:add',
            kwargs={
                'request_id': request_item.pk,
            }
        )
    )

    assert response.status_code == 302

    assert Answer.objects.filter(
        request=request_item
    ).count() == 1


@pytest.mark.django_db
def test_specialist_can_update_answer(
    client,
    specialist_user,
    user_request_factory,
    answer_factory,
):
    request_item = user_request_factory()

    answer = answer_factory(
        request_item=request_item,
        author=specialist_user,
        text='Старый ответ',
    )

    client.force_login(specialist_user)

    response = client.post(
        reverse(
            'answers:edit',
            kwargs={
                'request_id': request_item.pk,
            }
        ),
        {
            'text': 'Новый ответ',
        }
    )

    assert response.status_code == 302

    answer.refresh_from_db()

    assert answer.text == 'Новый ответ'
    assert answer.author == specialist_user


@pytest.mark.django_db
def test_specialist_cannot_delete_answer(
    client,
    specialist_user,
    user_request_factory,
    answer_factory,
):
    request_item = user_request_factory()

    answer = answer_factory(
        request_item=request_item,
        author=specialist_user,
    )

    client.force_login(specialist_user)

    response = client.post(
        reverse(
            'answers:delete',
            kwargs={
                'request_id': request_item.pk,
            }
        )
    )

    assert response.status_code == 403

    assert Answer.objects.filter(
        pk=answer.pk
    ).exists()


@pytest.mark.django_db
def test_app_admin_can_delete_answer(
    client,
    app_admin_user,
    user_request_factory,
    answer_factory,
    new_status,
):
    from statuses.models import RequestStatus

    working_status = RequestStatus.objects.get_or_create(
        name='В работе'
    )[0]

    request_item = user_request_factory(
        status=working_status
    )

    answer = answer_factory(
        request_item=request_item,
        author=app_admin_user,
    )

    client.force_login(app_admin_user)

    response = client.post(
        reverse(
            'answers:delete',
            kwargs={
                'request_id': request_item.pk,
            }
        )
    )

    assert response.status_code == 302

    assert not Answer.objects.filter(
        pk=answer.pk
    ).exists()

    request_item.refresh_from_db()

    assert request_item.status == new_status
