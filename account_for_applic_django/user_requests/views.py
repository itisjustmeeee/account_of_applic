
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
)
from django.contrib.auth.decorators import (
    login_required,
    permission_required,
)
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UserPassesTestMixin,
)
from django.core.exceptions import PermissionDenied
from django.urls import reverse_lazy

from common.mixins import DataMixin

from .models import UserRequest
from .utils import filter_requests
from .forms import (
    RequestFilterForm,
    UserRequestCreateForm,
    UserRequestUpdateForm,
    RequestStatusForm,
)

from statuses.models import RequestStatus

from users.permissions import (
    get_accessible_requests,
    can_edit_request,
    can_delete_request,
)

from django.views.decorators.http import require_http_methods


class UserRequestListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DataMixin,
    ListView,
):
    model = UserRequest
    template_name = 'user_requests/user_request.html'
    context_object_name = 'requests'

    permission_required = 'user_requests.view_userrequest'
    raise_exception = True

    title = 'Заявки'
    count_context_name = 'requests_count'
    keep_query_params = True

    def get_queryset(self):
        self.filter_form = RequestFilterForm(self.request.GET)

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


class UserRequestCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DataMixin,
    CreateView,
):
    model = UserRequest
    form_class = UserRequestCreateForm
    template_name = 'user_requests/create_request.html'
    success_url = reverse_lazy('user_requests:list')

    permission_required = 'user_requests.add_userrequest'
    raise_exception = True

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


class UserRequestDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DataMixin,
    DetailView,
):
    model = UserRequest
    template_name = 'user_requests/request_detail.html'
    context_object_name = 'request_item'
    pk_url_kwarg = 'request_id'

    permission_required = 'user_requests.view_userrequest'
    raise_exception = True

    title = 'Информация о заявке'

    def get_queryset(self):
        return get_accessible_requests(
            self.request.user
        )

    def get_additional_context(self):
        user = self.request.user

        can_status = user.has_perm(
            'user_requests.change_request_status'
        )

        can_add_answer = user.has_perm(
            'answers.add_answer'
        )

        can_edit_answer = user.has_perm(
            'answers.change_answer'
        )

        can_delete_answer = user.has_perm(
            'answers.delete_answer'
        )

        context = {
            'can_change_status': can_status,

            'can_manage_answers': (
                can_add_answer
                or can_edit_answer
                or can_delete_answer
            ),

            'can_add_answer': can_add_answer,
            'can_edit_answer': can_edit_answer,
            'can_delete_answer': can_delete_answer,

            'can_edit_request': can_edit_request(
                user,
                self.object
            ),

            'can_delete_request': can_delete_request(
                user,
                self.object
            ),
        }

        if can_status:
            context['status_form'] = RequestStatusForm(
                instance=self.object
            )

        return context


class UserRequestUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UserPassesTestMixin,
    DataMixin,
    UpdateView,
):
    model = UserRequest
    form_class = UserRequestUpdateForm
    template_name = 'user_requests/edit_request.html'
    context_object_name = 'request_item'
    pk_url_kwarg = 'request_id'
    success_url = reverse_lazy('user_requests:list')

    permission_required = 'user_requests.view_userrequest'
    raise_exception = True

    title = 'Редактирование заявки'

    def get_queryset(self):
        return get_accessible_requests(
            self.request.user
        )

    def test_func(self):
        return can_edit_request(
            self.request.user,
            self.get_object()
        )

    def form_valid(self, form):
        form.instance.user = self.object.user

        return super().form_valid(form)


@login_required
@permission_required(
    'user_requests.change_request_status',
    raise_exception=True
)
@require_POST
def changeRequestStatus(request, request_id):

    current_request = get_object_or_404(
        get_accessible_requests(request.user),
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
@require_http_methods(['GET', 'POST'])
def deleteRequest(request, request_id):

    current_request = get_object_or_404(
        get_accessible_requests(request.user),
        pk=request_id
    )

    if not can_delete_request(request.user, current_request):
        raise PermissionDenied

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
