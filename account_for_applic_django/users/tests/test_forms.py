import pytest

from users.forms import (
    CustomUserCreationForm,
    ProfileUpdateForm,
)


@pytest.mark.django_db
def test_registration_form_valid():
    form = CustomUserCreationForm(
        data={
            'username': 'new_test_user',
            'first_name': 'Иван',
            'last_name': 'Иванов',
            'email': 'new_user@example.com',
            'password1': 'Unique!TestPass_9362',
            'password2': 'Unique!TestPass_9362',
        }
    )

    assert form.is_valid(), form.errors


@pytest.mark.django_db
def test_registration_form_password_mismatch():
    form = CustomUserCreationForm(
        data={
            'username': 'new_test_user',
            'first_name': 'Иван',
            'last_name': 'Иванов',
            'email': 'new_user@example.com',
            'password1': 'Unique!TestPass_9362',
            'password2': 'Another!Pass_9362',
        }
    )

    assert not form.is_valid()
    assert 'password2' in form.errors


@pytest.mark.django_db
def test_registration_form_duplicate_username(test_user):
    form = CustomUserCreationForm(
        data={
            'username': test_user.username,
            'first_name': 'Иван',
            'last_name': 'Иванов',
            'email': 'another@example.com',
            'password1': 'Unique!TestPass_9362',
            'password2': 'Unique!TestPass_9362',
        }
    )

    assert not form.is_valid()
    assert 'username' in form.errors


@pytest.mark.django_db
def test_profile_update_form_valid(test_user):
    form = ProfileUpdateForm(
        instance=test_user,
        data={
            'first_name': 'Пётр',
            'last_name': 'Петров',
            'email': 'petr@example.com',
        }
    )

    assert form.is_valid(), form.errors

    updated_user = form.save()

    assert updated_user.first_name == 'Пётр'
    assert updated_user.last_name == 'Петров'
    assert updated_user.email == 'petr@example.com'


@pytest.mark.django_db
def test_profile_update_form_requires_first_name(test_user):
    form = ProfileUpdateForm(
        instance=test_user,
        data={
            'first_name': '',
            'last_name': 'Петров',
            'email': 'petr@example.com',
        }
    )

    assert not form.is_valid()
    assert 'first_name' in form.errors


@pytest.mark.django_db
def test_profile_update_form_requires_email(test_user):
    form = ProfileUpdateForm(
        instance=test_user,
        data={
            'first_name': 'Пётр',
            'last_name': 'Петров',
            'email': '',
        }
    )

    assert not form.is_valid()
    assert 'email' in form.errors


@pytest.mark.django_db
def test_profile_update_form_does_not_allow_username(test_user):
    form = ProfileUpdateForm(instance=test_user)

    assert 'username' not in form.fields
