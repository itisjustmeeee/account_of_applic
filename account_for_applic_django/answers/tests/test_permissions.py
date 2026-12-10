import pytest


@pytest.mark.django_db
def test_specialist_can_view_answers(specialist_user):
    assert specialist_user.has_perm(
        'answers.view_answer'
    )


@pytest.mark.django_db
def test_specialist_can_add_answers(specialist_user):
    assert specialist_user.has_perm(
        'answers.add_answer'
    )


@pytest.mark.django_db
def test_specialist_can_change_answers(specialist_user):
    assert specialist_user.has_perm(
        'answers.change_answer'
    )


@pytest.mark.django_db
def test_specialist_cannot_delete_answers(specialist_user):
    assert not specialist_user.has_perm(
        'answers.delete_answer'
    )


@pytest.mark.django_db
def test_operator_cannot_manage_answers(operator_user):
    assert not operator_user.has_perm(
        'answers.view_answer'
    )

    assert not operator_user.has_perm(
        'answers.add_answer'
    )

    assert not operator_user.has_perm(
        'answers.change_answer'
    )

    assert not operator_user.has_perm(
        'answers.delete_answer'
    )


@pytest.mark.django_db
def test_app_admin_has_all_answer_permissions(app_admin_user):
    assert app_admin_user.has_perm('answers.view_answer')
    assert app_admin_user.has_perm('answers.add_answer')
    assert app_admin_user.has_perm('answers.change_answer')
    assert app_admin_user.has_perm('answers.delete_answer')


@pytest.mark.django_db
def test_app_admin_is_not_superuser(app_admin_user):
    assert app_admin_user.is_staff is True
    assert app_admin_user.is_superuser is False
