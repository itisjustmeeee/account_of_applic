from .models import UserRequest
from statuses.models import RequestStatus
from .utils import filter_requests
from django.shortcuts import render, redirect, get_object_or_404
from .forms import (
    RequestFilterForm,
    UserRequestCreateForm,
    UserRequestUpdateForm,
    RequestStatusForm
)
from django.views.decorators.http import require_POST
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.urls import reverse_lazy
from common.mixins import DataMixin
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin

from users.permissions import is_app_admin, app_admin_required


def get_accessible_requests(user):

    requests = UserRequest.objects.select_related(
        'user',
        'category',
        'status'
    )

    if not is_app_admin(user):
        requests = requests.filter(user=user)

    return requests


class UserRequestListView(LoginRequiredMixin, DataMixin, ListView):

    model = UserRequest
    template_name = 'user_requests/user_request.html'
    context_object_name = 'requests'

    title = 'Заявки'
    count_context_name = 'requests_count'
    keep_query_params = True

    def get_queryset(self):
        self.filter_form = RequestFilterForm(self.request.GET)

        # Получаем только доступные пользователю заявки
        requests = get_accessible_requests(
            self.request.user
        ).order_by('-pk')

        if self.filter_form.is_valid():
            requests = filter_requests(
                requests,
                search=self.filter_form.cleaned_data['search'],
                status=self.filter_form.cleaned_data['status'],
                category=self.filter_form.cleaned_data['category'],
                priority=self.filter_form.cleaned_data['priority'],
                unanswered_only=self.filter_form.cleaned_data[
                    'unanswered_only'
                ],
            )
        else:
            requests = requests.none()

        return requests

    def get_additional_context(self):
        return {
            'filter_form': self.filter_form
        }


def page_not_found(request, exception):
    return render(
        request,
        '404.html',
        status=404
    )


class UserRequestCreateView(LoginRequiredMixin, DataMixin, CreateView):

    model = UserRequest
    form_class = UserRequestCreateForm
    template_name = 'user_requests/create_request.html'
    success_url = reverse_lazy('user_requests:list')

    title = 'Создание заявки'

    def form_valid(self, form):
        form.instance.user = self.request.user

        status = RequestStatus.objects.filter(
            name='Новая'
        ).first()

        if status is None:
            form.add_error(
                None,
                'Отсутствует статус "Новая"'
            )
            return self.form_invalid(form)

        form.instance.status = status

        return super().form_valid(form)


class UserRequestDetailView(LoginRequiredMixin, DataMixin, DetailView):

    model = UserRequest
    template_name = 'user_requests/request_detail.html'
    context_object_name = 'request_item'
    pk_url_kwarg = 'request_id'

    title = 'Информация о заявке'

    def get_queryset(self):
        return get_accessible_requests(
            self.request.user
        )

    def get_additional_context(self):

        can_admin = is_app_admin(self.request.user)

        context = {
            'can_change_status': can_admin,
            'can_manage_answers': can_admin,

            'can_edit_request': (
                can_admin or self.object.user_id == self.request.user.pk
            ),
            'can_delete_request': (
                can_admin or self.object.user_id == self.request.user.pk
            ),
        }

        if can_admin:
            context['status_form'] = RequestStatusForm(
                instance=self.object
            )

        return context


class UserRequestUpdateView(LoginRequiredMixin, DataMixin, UpdateView):

    model = UserRequest
    form_class = UserRequestUpdateForm
    template_name = 'user_requests/edit_request.html'
    context_object_name = 'request_item'
    pk_url_kwarg = 'request_id'
    success_url = reverse_lazy('user_requests:list')

    title = 'Редактирование заявки'

    def get_queryset(self):
        return get_accessible_requests(
            self.request.user
        )

    def form_valid(self, form):

        form.instance.user = self.object.user

        return super().form_valid(form)


@app_admin_required
@require_POST
def changeRequestStatus(request, request_id):

    current_request = get_object_or_404(
        UserRequest,
        pk=request_id
    )

    form = RequestStatusForm(
        request.POST,
        instance=current_request
    )

    if form.is_valid():
        form.save()

        return redirect(
            'user_requests:detail',
            request_id=request_id
        )

    return render(
        request,
        'user_requests/request_detail.html',
        {
            'request_item': current_request,
            'status_form': form,
            'can_change_status': True,
        },
        status=400
    )


@login_required
def deleteRequest(request, request_id):

    current_request = get_object_or_404(
        get_accessible_requests(request.user),
        pk=request_id
    )

    if request.method == 'POST':
        current_request.delete()
        return redirect('user_requests:list')

    return render(
        request,
        'user_requests/confirm_delete.html',
        {
            'request': current_request
        }
    )
