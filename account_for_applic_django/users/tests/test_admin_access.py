import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_staff_user_can_access_admin(
    client,
    django_user_model,
):
    staff_user = django_user_model.objects.create_user(
        username='staff_test',
        password='TestPassword123!',
        is_staff=True,
        is_superuser=False,
    )

    client.force_login(staff_user)

    response = client.get(reverse('admin:index'))

    assert response.status_code == 200


@pytest.mark.django_db
def test_non_staff_user_cannot_access_admin(
    client,
    django_user_model,
    app_admin_group,
):
    user = django_user_model.objects.create_user(
        username='non_staff_test',
        password='TestPassword123!',
        is_staff=False,
        is_superuser=False,
    )

    user.groups.add(app_admin_group)

    client.force_login(user)

    response = client.get(reverse('admin:index'))

    assert response.status_code == 302
    assert reverse('admin:login') in response.url
