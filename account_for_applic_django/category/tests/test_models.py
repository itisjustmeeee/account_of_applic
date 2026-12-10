import pytest

from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError

from category.models import Category


@pytest.mark.django_db
def test_create_category():
    category = Category.objects.create(
        name='Новая категория',
        description='Описание категории',
    )

    assert category.pk is not None
    assert category.name == 'Новая категория'
    assert category.description == 'Описание категории'


@pytest.mark.django_db
def test_category_str():
    category = Category.objects.create(
        name='Техника'
    )

    assert str(category) == 'Техника'


@pytest.mark.django_db
def test_category_name_is_unique(category):
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Category.objects.create(
                name=category.name
            )


@pytest.mark.django_db
def test_category_can_have_empty_description():
    category = Category.objects.create(
        name='Без описания',
    )

    assert category.description == ''


@pytest.mark.django_db
def test_category_ordering():
    first = Category.objects.create(
        name='Первая категория'
    )

    second = Category.objects.create(
        name='Вторая категория'
    )

    categories = list(Category.objects.all())

    assert categories == [first, second]


@pytest.mark.django_db
def test_category_cannot_be_deleted_if_has_requests(
    category,
    user_request_factory,
):
    user_request_factory(category=category)

    with pytest.raises(ProtectedError):
        category.delete()
