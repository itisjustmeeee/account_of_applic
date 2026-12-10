import pytest

from django.urls import reverse

from users.models import UserProfile


@pytest.mark.django_db
def test_user_registration(
    client,
    django_user_model,
):
    response = client.post(
        reverse('register'),
        {
            'username': 'registered_user',
            'email': 'registered@example.com',
            'first_name': 'Иван',
            'last_name': 'Иванов',
            'password1': 'Unique!TestPass_9362',
            'password2': 'Unique!TestPass_9362',
        }
    )

    assert response.status_code == 302

    assert django_user_model.objects.filter(
        username='registered_user'
    ).exists()


@pytest.mark.django_db
def test_user_login(client, django_user_model):
    password = 'Unique!TestPass_9362'

    django_user_model.objects.create_user(
        username='login_test',
        password=password,
    )

    result = client.login(
        username='login_test',
        password=password,
    )

    assert result is True
    assert '_auth_user_id' in client.session


@pytest.mark.django_db
def test_login_with_wrong_password(
    client,
    django_user_model,
):
    django_user_model.objects.create_user(
        username='login_test',
        password='Unique!TestPass_9362',
    )

    result = client.login(
        username='login_test',
        password='WrongPassword123!',
    )

    assert result is False


@pytest.mark.django_db
def test_user_logout(
    client,
    django_user_model,
):
    user = django_user_model.objects.create_user(
        username='logout_test',
        password='Unique!TestPass_9362',
    )

    client.force_login(user)

    assert '_auth_user_id' in client.session

    response = client.post(
        reverse('logout')
    )

    assert response.status_code == 302
    assert '_auth_user_id' not in client.session


@pytest.mark.django_db
def test_profile_requires_authentication(client):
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

    assert UserProfile.objects.filter(
        user=test_user
    ).exists()


@pytest.mark.django_db
def test_password_reset_sends_email(
    client,
    test_user,
    mailoutbox,
    locmem_email_backend,
):
    response = client.post(
        reverse('password_reset'),
        {
            'email': test_user.email,
        }
    )

    assert response.status_code == 302
    assert len(mailoutbox) == 1
    assert test_user.email in mailoutbox[0].to
