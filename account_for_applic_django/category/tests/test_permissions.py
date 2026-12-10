import pytest


@pytest.mark.django_db
def test_app_admin_has_category_permissions(app_admin_user):
    assert app_admin_user.has_perm('category.view_category')
    assert app_admin_user.has_perm('category.add_category')
    assert app_admin_user.has_perm('category.change_category')
    assert app_admin_user.has_perm('category.delete_category')


@pytest.mark.django_db
def test_operator_has_no_category_permissions(operator_user):
    assert not operator_user.has_perm('category.view_category')
    assert not operator_user.has_perm('category.add_category')
    assert not operator_user.has_perm('category.change_category')
    assert not operator_user.has_perm('category.delete_category')


@pytest.mark.django_db
def test_specialist_has_no_category_permissions(specialist_user):
    assert not specialist_user.has_perm('category.view_category')
    assert not specialist_user.has_perm('category.add_category')
    assert not specialist_user.has_perm('category.change_category')
    assert not specialist_user.has_perm('category.delete_category')


@pytest.mark.django_db
def test_regular_user_has_no_category_permissions(test_user):
    assert not test_user.has_perm('category.view_category')
    assert not test_user.has_perm('category.add_category')
    assert not test_user.has_perm('category.change_category')
    assert not test_user.has_perm('category.delete_category')
