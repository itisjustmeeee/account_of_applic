from django.shortcuts import render, redirect, get_object_or_404
from .models import Category
from .forms import CategoryForm
from django.db.models.deletion import ProtectedError
from django.db.models import Count
from django.views.generic import ListView, CreateView, UpdateView
from django.urls import reverse_lazy
from common.mixins import DataMixin
from users.permissions import AppAdminRequiredMixin
from users.permissions import app_admin_required


class CategoryListView(AppAdminRequiredMixin, DataMixin, ListView):
    model = Category
    template_name = 'category/category_list.html'
    context_object_name = 'categories'

    title = 'Категории'
    count_context_name = 'categories_count'

    def get_queryset(self):
        return Category.objects.annotate(
            requests_count=Count('requests')
        ).order_by('name')


class CategoryCreateView(AppAdminRequiredMixin, DataMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = 'category/create_category.html'
    success_url = reverse_lazy('category:list')

    title = 'Добавление категории'


class CategoryUpdateView(AppAdminRequiredMixin, DataMixin, UpdateView):
    model = Category
    form_class = CategoryForm
    template_name = 'category/edit_category.html'
    context_object_name = 'category'
    pk_url_kwarg = 'category_id'
    success_url = reverse_lazy('category:list')

    title = 'Редактирование категории'


@app_admin_required
def deleteCategory(request, category_id):
    current_category = get_object_or_404(
        Category,
        pk=category_id
    )

    requests_count = current_category.requests.count()

    if request.method == 'POST':

        if requests_count > 0:
            return render(
                request,
                'category/confirm_delete.html',
                {
                    'category': current_category,
                    'requests_count': requests_count,
                    'error': 'Нельзя удалить категорию, которая есть в заявках'
                },
                status=409,
            )

        try:
            current_category.delete()

        except ProtectedError:
            return render(
                request,
                'category/confirm_delete.html',
                {
                    'category': current_category,
                    'requests_count': current_category.requests.count(),
                    'error': 'Категория используется и не может быть удалена',
                },
                status=409,
            )

        return redirect(
            'category:list'
        )

    return render(
        request,
        'category/confirm_delete.html',
        {
            'category': current_category,
            'requests_count': requests_count,
        }
    )
