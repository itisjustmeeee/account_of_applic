import pytest
from django import forms

from category.forms import CategoryForm
from category.models import Category


def test_category_form_contains_expected_fields():
    form = CategoryForm()

    assert set(form.fields) == {
        'name',
        'description',
    }


def test_category_form_has_correct_labels():
    form = CategoryForm()

    assert form.fields['name'].label == 'Название категории'
    assert form.fields['description'].label == 'Описание категории'


def test_category_form_has_correct_widgets():
    form = CategoryForm()

    # Проверяем виджет названия.
    assert isinstance(
        form.fields['name'].widget,
        forms.TextInput,
    )

    assert form.fields['name'].widget.attrs['placeholder'] == (
        'Введите название категории'
    )

    # Проверяем виджет описания.
    assert isinstance(
        form.fields['description'].widget,
        forms.Textarea,
    )

    assert form.fields['description'].widget.attrs['placeholder'] == (
        'Введите описание категории'
    )

    assert form.fields['description'].widget.attrs['rows'] == 4


@pytest.mark.django_db
def test_category_form_accepts_valid_data():
    form = CategoryForm(
        data={
            'name': 'Тестовая категория',
            'description': 'Описание тестовой категории',
        }
    )

    assert form.is_valid(), form.errors


def test_category_form_rejects_empty_name():
    form = CategoryForm(
        data={
            'name': '',
            'description': 'Описание категории',
        }
    )

    assert not form.is_valid()
    assert 'name' in form.errors


@pytest.mark.django_db
def test_category_form_saves_category():
    form = CategoryForm(
        data={
            'name': 'Категория из теста формы',
            'description': 'Проверка сохранения категории',
        }
    )

    assert form.is_valid(), form.errors

    category = form.save()

    assert isinstance(category, Category)
    assert category.pk is not None
    assert category.name == 'Категория из теста формы'
    assert category.description == 'Проверка сохранения категории'
