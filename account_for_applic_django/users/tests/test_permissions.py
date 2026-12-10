import pytest


@pytest.mark.django_db
def test_app_admin_has_user_profile_permission(app_admin_user):
    assert app_admin_user.has_perm(
        'users.view_userprofile'
    )


@pytest.mark.django_db
def test_operator_has_no_user_profile_permission(operator_user):
    assert not operator_user.has_perm(
        'users.view_userprofile'
    )


@pytest.mark.django_db
def test_specialist_has_no_user_profile_permission(specialist_user):
    assert not specialist_user.has_perm(
        'users.view_userprofile'
    )


@pytest.mark.django_db
def test_regular_user_has_no_user_profile_permission(test_user):
    assert not test_user.has_perm(
        'users.view_userprofile'
    )


@pytest.mark.django_db
def test_staff_without_group_permissions(
    django_user_model,
):
    user = django_user_model.objects.create_user(
        username='staff_without_permissions',
        password='Unique!TestPass_9362',
        is_staff=True,
        is_superuser=False,
    )

    assert user.is_staff is True
    assert user.is_superuser is False

    assert not user.has_perm(
        'users.view_userprofile'
    )
