
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models.deletion import ProtectedError
from django.db.models import Count
from django.views.generic import ListView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required, permission_required

from common.mixins import DataMixin

from .models import Category
from .forms import CategoryForm

from users.permissions import AppPermissionRequiredMixin


class CategoryListView(AppPermissionRequiredMixin, DataMixin, ListView):
    model = Category
    template_name = 'category/category_list.html'
    context_object_name = 'categories'

    permission_required = 'category.view_category'

    title = 'Категории'
    count_context_name = 'categories_count'

    def get_queryset(self):
        return Category.objects.annotate(
            requests_count=Count('requests')
        ).order_by('name')

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.contrib.auth.views import redirect_to_login
            return redirect_to_login(request.get_full_path())

        if not request.user.has_perm(self.permission_required):
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied

        return super().dispatch(request, *args, **kwargs)


class CategoryCreateView(AppPermissionRequiredMixin, DataMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = 'category/create_category.html'
    success_url = reverse_lazy('category:list')

    permission_required = 'category.add_category'
    title = 'Добавление категории'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.contrib.auth.views import redirect_to_login
            return redirect_to_login(request.get_full_path())

        if not request.user.has_perm(self.permission_required):
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied

        return super().dispatch(request, *args, **kwargs)


class CategoryUpdateView(AppPermissionRequiredMixin, DataMixin, UpdateView):
    model = Category
    form_class = CategoryForm
    template_name = 'category/edit_category.html'
    context_object_name = 'category'
    pk_url_kwarg = 'category_id'
    success_url = reverse_lazy('category:list')

    permission_required = 'category.change_category'
    title = 'Редактирование категории'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.contrib.auth.views import redirect_to_login
            return redirect_to_login(request.get_full_path())

        if not request.user.has_perm(self.permission_required):
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied

        return super().dispatch(request, *args, **kwargs)


@login_required
@permission_required('category.delete_category', raise_exception=True)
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

        return redirect('category:list')

    return render(
        request,
        'category/confirm_delete.html',
        {
            'category': current_category,
            'requests_count': requests_count,
        }
    )
