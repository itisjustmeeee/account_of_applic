import pytest

from django.core.files.uploadedfile import SimpleUploadedFile
from answers.forms import AnswerCreateForm
from answers.models import Answer


@pytest.mark.parametrize(
    "filename",
    [
        "document.pdf",
        "image.png",
        "photo.jpg",
        "photo.jpeg",
        "document.docx",
    ],
)
def test_answer_form_accepts_allowed_extensions(filename):
    uploaded_file = SimpleUploadedFile(
        name=filename,
        content=b"test file content",
        content_type="application/octet-stream",
    )

    form = AnswerCreateForm(
        data={"text": "Текст ответа"},
        files={"attachment": uploaded_file},
    )

    assert form.is_valid(), form.errors


@pytest.mark.parametrize(
    "filename",
    [
        "script.exe",
        "archive.zip",
        "document.txt",
        "image.gif",
    ],
)
def test_answer_form_rejects_forbidden_extensions(filename):
    uploaded_file = SimpleUploadedFile(
        name=filename,
        content=b"test file content",
        content_type="application/octet-stream",
    )

    form = AnswerCreateForm(
        data={"text": "Текст ответа"},
        files={"attachment": uploaded_file},
    )

    assert not form.is_valid()
    assert "attachment" in form.errors


MAX_FILE_SIZE = 20 * 1024 * 1024


def test_answer_form_accepts_file_of_maximum_size():
    uploaded_file = SimpleUploadedFile(
        name="document.pdf",
        content=b"x" * MAX_FILE_SIZE,
        content_type="application/pdf",
    )

    form = AnswerCreateForm(
        data={"text": "Текст ответа"},
        files={"attachment": uploaded_file},
    )

    assert form.is_valid(), form.errors


def test_answer_form_rejects_file_larger_than_maximum_size():
    uploaded_file = SimpleUploadedFile(
        name="document.pdf",
        content=b"x" * (MAX_FILE_SIZE + 1),
        content_type="application/pdf",
    )

    form = AnswerCreateForm(
        data={"text": "Текст ответа"},
        files={"attachment": uploaded_file},
    )

    assert not form.is_valid()
    assert "attachment" in form.errors


@pytest.mark.django_db
def test_answer_attachment_is_saved(
    user_request_factory,
    test_user,
    media_root,
):
    request_item = user_request_factory()

    uploaded_file = SimpleUploadedFile(
        name="answer.pdf",
        content=b"PDF test content",
        content_type="application/pdf",
    )

    form = AnswerCreateForm(
        data={"text": "Ответ на заявку"},
        files={"attachment": uploaded_file},
    )

    assert form.is_valid(), form.errors

    answer = form.save(commit=False)
    answer.request = request_item
    answer.author = test_user
    answer.save()

    assert answer.attachment
    assert answer.attachment.name.startswith("answer_attachments/")
    assert answer.attachment.storage.exists(answer.attachment.name)


@pytest.mark.django_db
def test_deleting_answer_removes_attachment(
    user_request_factory,
    test_user,
    media_root,
):
    request_item = user_request_factory()

    uploaded_file = SimpleUploadedFile(
        name="answer.pdf",
        content=b"PDF test content",
        content_type="application/pdf",
    )

    answer = Answer.objects.create(
        request=request_item,
        author=test_user,
        text="Ответ с вложением",
        attachment=uploaded_file,
    )

    storage = answer.attachment.storage
    file_name = answer.attachment.name

    assert storage.exists(file_name)

    answer.delete()

    assert not storage.exists(file_name)
