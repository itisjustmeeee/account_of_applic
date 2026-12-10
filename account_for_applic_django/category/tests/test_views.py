import pytest

from django.urls import reverse

from category.models import Category


@pytest.mark.django_db
def test_category_list_requires_permission(
    client,
    operator_user,
):
    client.force_login(operator_user)

    response = client.get(
        reverse('category:list')
    )

    assert response.status_code == 403


@pytest.mark.django_db
def test_app_admin_can_open_category_list(
    client,
    app_admin_user,
):
    client.force_login(app_admin_user)

    response = client.get(
        reverse('category:list')
    )

    assert response.status_code == 200


@pytest.mark.django_db
def test_app_admin_can_open_category_create(
    client,
    app_admin_user,
):
    client.force_login(app_admin_user)

    response = client.get(
        reverse('category:create')
    )

    assert response.status_code == 200


@pytest.mark.django_db
def test_app_admin_can_create_category(
    client,
    app_admin_user,
):
    client.force_login(app_admin_user)

    response = client.post(
        reverse('category:create'),
        {
            'name': 'Новая тестовая категория',
            'description': 'Описание категории',
        }
    )

    assert response.status_code == 302

    assert Category.objects.filter(
        name='Новая тестовая категория'
    ).exists()


@pytest.mark.django_db
def test_operator_cannot_create_category(
    client,
    operator_user,
):
    client.force_login(operator_user)

    response = client.post(
        reverse('category:create'),
        {
            'name': 'Запрещённая категория',
            'description': 'Тест',
        }
    )

    assert response.status_code == 403

    assert not Category.objects.filter(
        name='Запрещённая категория'
    ).exists()


@pytest.mark.django_db
def test_app_admin_can_update_category(
    client,
    app_admin_user,
    category,
):
    client.force_login(app_admin_user)

    response = client.post(
        reverse(
            'category:edit',
            kwargs={'category_id': category.pk},
        ),
        {
            'name': 'Изменённая категория',
            'description': 'Новое описание',
        }
    )

    assert response.status_code == 302

    category.refresh_from_db()

    assert category.name == 'Изменённая категория'


@pytest.mark.django_db
def test_operator_cannot_delete_category(
    client,
    operator_user,
    category,
):
    client.force_login(operator_user)

    response = client.post(
        reverse(
            'category:delete',
            kwargs={'category_id': category.pk},
        )
    )

    assert response.status_code == 403

    assert Category.objects.filter(
        pk=category.pk
    ).exists()
