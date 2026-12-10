import pytest

from django.urls import reverse
from users.models import UserProfile


@pytest.mark.django_db
def test_profile_requires_login(client):
    response = client.get(
        reverse('users:profile')
    )

    assert response.status_code == 302
    assert '/accounts/login/' in response.url


@pytest.mark.django_db
def test_profile_view_creates_profile(
    client,
    test_user,
):
    client.force_login(test_user)

    assert not UserProfile.objects.filter(
        user=test_user
    ).exists()

    response = client.get(
        reverse('users:profile')
    )

    assert response.status_code == 200

    profile = UserProfile.objects.get(
        user=test_user
    )

    assert profile.role == UserProfile.RoleChoises.USER


@pytest.mark.django_db
def test_profile_view_does_not_create_duplicate_profile(
    client,
    user_profile,
):
    client.force_login(user_profile.user)

    client.get(reverse('users:profile'))
    client.get(reverse('users:profile'))

    assert UserProfile.objects.filter(
        user=user_profile.user
    ).count() == 1


@pytest.mark.django_db
def test_user_can_open_own_profile_edit_page(
    client,
    test_user,
):
    client.force_login(test_user)

    response = client.get(
        reverse('users:profile_edit')
    )

    assert response.status_code == 200
    assert 'username' not in response.context['form'].fields


@pytest.mark.django_db
def test_user_can_update_own_profile(
    client,
    test_user,
):
    client.force_login(test_user)

    response = client.post(
        reverse('users:profile_edit'),
        {
            'first_name': 'Александр',
            'last_name': 'Смирнов',
            'email': 'alex@example.com',
        }
    )

    assert response.status_code == 302

    test_user.refresh_from_db()

    assert test_user.first_name == 'Александр'
    assert test_user.last_name == 'Смирнов'
    assert test_user.email == 'alex@example.com'


@pytest.mark.django_db
def test_user_cannot_change_username_through_profile(
    client,
    test_user,
):
    client.force_login(test_user)

    original_username = test_user.username

    response = client.post(
        reverse('users:profile_edit'),
        {
            'username': 'changed_username',
            'first_name': 'Новое имя',
            'last_name': 'Новая фамилия',
            'email': 'changed@example.com',
        }
    )

    assert response.status_code == 302

    test_user.refresh_from_db()

    assert test_user.username == original_username


@pytest.mark.django_db
def test_app_admin_can_view_user_detail(
    client,
    app_admin_user,
    user_profile,
):
    client.force_login(app_admin_user)

    response = client.get(
        reverse(
            'users:detail',
            kwargs={
                'user_id': user_profile.user_id,
            }
        )
    )

    assert response.status_code == 200
    assert response.context['profile'] == user_profile


@pytest.mark.django_db
def test_regular_user_cannot_view_other_user_detail(
    client,
    test_user,
    user_profile,
):
    client.force_login(test_user)

    response = client.get(
        reverse(
            'users:detail',
            kwargs={
                'user_id': user_profile.user_id,
            }
        )
    )

    assert response.status_code == 403
