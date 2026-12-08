from user_requests.models import UserRequest
from statuses.models import RequestStatus
from .models import Answer
from user_requests.utils import filter_requests
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from user_requests.forms import AnswerRequestFilterForm
from .forms import AnswerCreateForm
from django.views.generic import ListView, CreateView, UpdateView
from django.urls import reverse_lazy
from common.mixins import DataMixin
from users.permissions import AppAdminRequiredMixin
from users.permissions import app_admin_required


class AnswerRequestListView(AppAdminRequiredMixin, DataMixin, ListView):

    model = UserRequest
    template_name = 'answers/answer_list.html'
    context_object_name = 'requests'

    title = 'Заявки без ответа'
    count_context_name = 'requests_count'
    keep_query_params = True

    def get_queryset(self):
        self.filter_form = AnswerRequestFilterForm(self.request.GET)

        requests = UserRequest.objects.filter(
            answer_record__isnull=True
        ).select_related(
            'user',
            'category',
            'status',
        ).order_by('-pk')

        if self.filter_form.is_valid():
            requests = filter_requests(
                requests,
                search=self.filter_form.cleaned_data['search'],
                status=self.filter_form.cleaned_data['status'],
                category=self.filter_form.cleaned_data['category'],
                priority=self.filter_form.cleaned_data['priority'],
            )
        else:
            requests = requests.none()

        return requests

    def get_additional_context(self):
        return {
            'filter_form': self.filter_form
        }


class AnswerCreateView(AppAdminRequiredMixin, DataMixin, CreateView):

    model = Answer
    form_class = AnswerCreateForm
    template_name = 'answers/add_answer.html'
    success_url = reverse_lazy('answers:list')

    title = 'Добавление ответа'

    def dispatch(self, request, *args, **kwargs):
        self.request_item = get_object_or_404(
            UserRequest.objects.select_related(
                'user',
                'category',
                'status',
            ),
            pk=kwargs['request_id']
        )

        if Answer.objects.filter(
            request=self.request_item
        ).exists():
            return redirect('answers:list')

        return super().dispatch(request, *args, **kwargs)

    def get_additional_context(self):
        return {
            'request_item': self.request_item
        }

    def form_valid(self, form):
        completed_status = RequestStatus.objects.filter(
            name='Завершена'
        ).first()

        if completed_status is None:
            form.add_error(
                None,
                'Отсутствует статус "Завершена"',
            )
            return self.form_invalid(form)

        form.instance.request = self.request_item
        form.instance.author = self.request.user

        with transaction.atomic():
            response = super().form_valid(form)

            self.request_item.status = completed_status
            self.request_item.save(
                update_fields=['status']
            )

        return response


class AnswerUpdateView(AppAdminRequiredMixin, DataMixin, UpdateView):

    model = Answer
    form_class = AnswerCreateForm
    template_name = 'answers/edit_answer.html'
    context_object_name = 'answer'
    success_url = reverse_lazy('answers:list')

    title = 'Редактирование ответа'

    def get_queryset(self):
        return Answer.objects.select_related(
            'request',
            'author',
        )

    def get_object(self, queryset=None):
        if queryset is None:
            queryset = self.get_queryset()

        return get_object_or_404(
            queryset,
            request_id=self.kwargs['request_id']
        )

    def form_valid(self, form):
        form.instance.author = self.object.author
        return super().form_valid(form)


@app_admin_required
def deleteAnswer(request, request_id):

    current_request = get_object_or_404(
        UserRequest,
        pk=request_id
    )

    answer = get_object_or_404(
        Answer,
        request=current_request
    )

    if request.method == 'POST':

        in_progress_status = get_object_or_404(
            RequestStatus,
            name='Новая'
        )

        with transaction.atomic():

            answer.delete()

            current_request.status = in_progress_status
            current_request.save(
                update_fields=['status']
            )

        return redirect(
            'user_requests:detail',
            request_id=request_id
        )

    return render(
        request,
        'answers/confirm_delete.html',
        {
            'answer': answer,
            'request': current_request,
        }
    )
