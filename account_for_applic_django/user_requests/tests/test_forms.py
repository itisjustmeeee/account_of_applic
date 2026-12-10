import pytest

from user_requests.forms import UserRequestCreateForm
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
def test_request_create_form_valid(category):
    form = UserRequestCreateForm(
        data={
            'category': category.pk,
            'description': 'Корректное описание заявки',
            'priority': 'high',
        }
    )

    assert form.is_valid(), form.errors


@pytest.mark.django_db
def test_request_form_rejects_empty_description(category):
    form = UserRequestCreateForm(
        data={
            'category': category.pk,
            'description': '',
            'priority': 'medium',
        }
    )

    assert not form.is_valid()
    assert 'description' in form.errors


@pytest.mark.django_db
def test_request_form_rejects_invalid_attachment(category):
    invalid_file = SimpleUploadedFile(
        'malware.exe',
        b'test file content',
        content_type='application/octet-stream',
    )

    form = UserRequestCreateForm(
        data={
            'category': category.pk,
            'description': 'Проверка вложения',
            'priority': 'medium',
        },
        files={
            'attachment': invalid_file,
        },
    )

    assert not form.is_valid()
    assert 'attachment' in form.errors


@pytest.mark.django_db
def test_invalid_form_does_not_create_request(
    category,
    test_user,
):
    from user_requests.models import UserRequest

    initial_count = UserRequest.objects.count()

    form = UserRequestCreateForm(
        data={
            'category': category.pk,
            'description': '',
            'priority': 'medium',
        }
    )

    assert not form.is_valid()

    assert UserRequest.objects.count() == initial_count
