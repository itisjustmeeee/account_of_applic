import pytest


@pytest.mark.django_db
def test_custom_user_creation(django_user_model):
    user = django_user_model.objects.create_user(
        username='new_test_user',
        email='new@example.com',
        password='StrongTestPassword123!',
    )

    assert user.pk is not None
    assert user.username == 'new_test_user'
    assert user.email == 'new@example.com'
    assert user.is_active is True


@pytest.mark.django_db
def test_password_is_hashed(django_user_model):
    raw_password = 'StrongTestPassword123!'

    user = django_user_model.objects.create_user(
        username='password_test',
        password=raw_password,
    )

    assert user.password != raw_password
    assert user.check_password(raw_password)
    assert not user.check_password('WrongPassword123!')


@pytest.mark.django_db
def test_user_profile_has_user(user_profile, test_user):
    assert user_profile.user == test_user
    assert test_user.profile == user_profile
