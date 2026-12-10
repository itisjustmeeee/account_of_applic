import pytest

from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError

from answers.models import Answer


@pytest.mark.django_db
def test_create_answer(
    user_request_factory,
    specialist_user,
    answer_factory,
):
    request_item = user_request_factory()

    answer = answer_factory(
        request_item=request_item,
        author=specialist_user,
        text='Заявка обработана',
    )

    assert answer.pk is not None
    assert answer.request == request_item
    assert answer.author == specialist_user
    assert answer.text == 'Заявка обработана'


@pytest.mark.django_db
def test_answer_str(
    user_request_factory,
    answer_factory,
):
    request_item = user_request_factory()

    answer = answer_factory(
        request_item=request_item
    )

    assert str(answer) == (
        f'Ответ на заявку №{request_item.pk}'
    )


@pytest.mark.django_db
def test_answer_can_have_no_author(
    user_request_factory,
    answer_factory,
):
    request_item = user_request_factory()

    answer = answer_factory(
        request_item=request_item,
        author=None,
    )

    assert answer.author is None


@pytest.mark.django_db
def test_answer_has_one_to_one_request_relationship(
    user_request_factory,
    answer_factory,
):
    request_item = user_request_factory()

    answer = answer_factory(
        request_item=request_item
    )

    assert request_item.answer_record == answer


@pytest.mark.django_db
def test_only_one_answer_per_request(
    user_request_factory,
    answer_factory,
):
    request_item = user_request_factory()

    answer_factory(request_item=request_item)

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            answer_factory(request_item=request_item)


@pytest.mark.django_db
def test_answer_deleted_when_request_is_deleted(
    user_request_factory,
    answer_factory,
):
    request_item = user_request_factory()

    answer = answer_factory(
        request_item=request_item
    )

    answer_id = answer.pk

    request_item.delete()

    assert not Answer.objects.filter(
        pk=answer_id
    ).exists()


@pytest.mark.django_db
def test_answer_author_cannot_be_deleted(
    request_owner,
    test_user,
    user_request_factory,
    answer_factory,
):
    request_item = user_request_factory(
        user=request_owner
    )

    answer_factory(
        request_item=request_item,
        author=test_user,
    )

    with pytest.raises(ProtectedError):
        test_user.delete()


@pytest.mark.django_db
def test_answer_ordering(
    user_request_factory,
    answer_factory,
):
    first_request = user_request_factory()
    second_request = user_request_factory()

    first_answer = answer_factory(
        request_item=first_request
    )

    second_answer = answer_factory(
        request_item=second_request
    )

    answers = list(Answer.objects.all())

    assert answers.index(first_answer) < answers.index(second_answer)
