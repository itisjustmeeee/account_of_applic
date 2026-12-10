
from django import forms

from answers.forms import AnswerCreateForm


def test_answer_form_contains_expected_fields():
    form = AnswerCreateForm()

    assert set(form.fields) == {
        'text',
        'attachment',
    }


def test_answer_form_has_correct_labels():
    form = AnswerCreateForm()

    assert form.fields['text'].label == 'Текст ответа на заявку'

    assert form.fields['attachment'].label == (
        'Прикрепить файл (необязательно)'
    )


def test_answer_form_has_correct_widgets():
    form = AnswerCreateForm()

    # Проверяем поле текста.
    assert isinstance(
        form.fields['text'].widget,
        forms.Textarea,
    )

    assert form.fields['text'].widget.attrs['rows'] == 6

    assert form.fields['text'].widget.attrs['placeholder'] == (
        'Введите ответ...'
    )

    # Проверяем поле вложения.
    assert form.fields['attachment'].widget.attrs['accept'] == (
        '.pdf,.png,.jpg,.jpeg,.docx'
    )


def test_answer_attachment_is_optional():
    form = AnswerCreateForm()

    assert form.fields['attachment'].required is False


def test_answer_form_accepts_text_without_attachment():
    form = AnswerCreateForm(
        data={
            'text': 'Текст ответа на заявку',
        }
    )

    assert form.is_valid(), form.errors


def test_answer_form_rejects_empty_text():
    form = AnswerCreateForm(
        data={
            'text': '',
        }
    )

    assert not form.is_valid()
    assert 'text' in form.errors
